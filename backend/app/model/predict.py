"""Predict monthly carbon for a boundary + date range.

Two modes:
  * REAL: GEE initialized + XGBoost model present. Builds the masked monthly median
    composite, samples the 7 index bands PER PIXEL over the boundary, runs the model to
    get above-ground biomass (AGB) per pixel, converts AGB -> carbon, and aggregates to
    a mean carbon density (t C/ha).
  * DEMO: no GEE/model. Returns deterministic synthetic carbon so the UI works E2E.

Model contract (from the MSc deployment bundle, see app/model/model_meta.json):
  * XGBoost booster predicting AGB in tonnes for one Sentinel-2 pixel (~0.01 ha).
  * Carbon = carbon_fraction * (1 + root_shoot) * AGB  (0.47 * 1.24 by default).
  * The model is per-pixel, so we score pixels locally (GEE can't run XGBoost) and
    aggregate afterwards — never feed region-mean indices to a tree model (invariant #2).
"""
import json
import hashlib
from functools import lru_cache
from pathlib import Path

from app.config import get_settings
from app.gee.auth import init_ee
from app.gee.indices import INDEX_ORDER

_MODEL_DIR = Path(__file__).resolve().parent


@lru_cache
def load_meta() -> dict:
    p = Path(get_settings().model_meta_path)
    return json.loads(p.read_text()) if p.exists() else {"feature_order": INDEX_ORDER}


@lru_cache
def load_model():
    """Return the fitted XGBoost booster, or None if the file is absent (-> DEMO)."""
    meta = load_meta()
    model_path = _MODEL_DIR / meta.get("model_file", "xgboost_model.json")
    if not model_path.exists():
        return None
    import xgboost as xgb

    booster = xgb.Booster()
    booster.load_model(str(model_path))
    return booster


def _agb_to_carbon(agb, meta: dict):
    """Convert above-ground biomass to total carbon using the MSc factors."""
    cf = meta.get("carbon_factors", {"carbon_fraction": 0.47, "root_shoot": 0.24})
    return cf["carbon_fraction"] * (1 + cf["root_shoot"]) * agb


def _demo_carbon(area_label: str, start: str) -> float:
    """Deterministic pseudo value in a realistic range (~60-95 t C/ha)."""
    h = int(hashlib.sha256(f"{area_label}|{start}".encode()).hexdigest(), 16)
    return round(60 + (h % 3500) / 100.0, 1)


def is_demo() -> bool:
    s = get_settings()
    if s.demo_mode:
        return True
    return not (init_ee() and load_model() is not None)


def predict_carbon(area_label: str, boundary, start: str, end: str) -> float:
    """Predicted mean carbon density (t C/ha) for the boundary over [start, end]."""
    if is_demo():
        return _demo_carbon(area_label, start)

    import ee
    import numpy as np
    import xgboost as xgb
    from app.gee.composites import monthly_median, feature_stack, S2_SR

    meta = load_meta()
    order = meta.get("feature_order", INDEX_ORDER)
    booster = load_model()

    # filterDate is end-exclusive, so an empty/backwards range yields a cryptic GEE error.
    if str(start) >= str(end):
        raise ValueError(f"Date range end ({end}) must be after its start ({start}).")

    # Fail fast with a clear message when the date range has no Sentinel-2 scenes
    # (e.g. future dates, or before the mission started) rather than a cryptic band error.
    n_scenes = (
        ee.ImageCollection(S2_SR)
        .filterBounds(boundary)
        .filterDate(start, end)
        .filter(ee.Filter.lt("CLOUDY_PIXEL_PERCENTAGE", 60))
        .size()
        .getInfo()
    )
    if not n_scenes:
        raise ValueError(
            f"No Sentinel-2 imagery found for {area_label} between {start} and {end}. "
            "Sentinel-2 data starts in mid-2015 — try a wider or more recent date range."
        )

    composite = monthly_median(boundary, start, end)
    stack = feature_stack(composite, order)

    # Sample the index bands per pixel; the model is pixel-level so we score locally.
    fc = stack.sample(
        region=boundary,
        scale=10,
        numPixels=int(meta.get("sample_pixels", 5000)),
        dropNulls=True,
        geometries=False,
    ).getInfo()

    feats = fc.get("features", [])
    rows = [
        [p[b] for b in order]
        for f in feats
        if all((p := f["properties"]).get(b) is not None for b in order)
    ]
    if not rows:
        raise ValueError("No valid Sentinel-2 pixels for this area/date (cloud or gap).")

    arr = np.asarray(rows, dtype=float)
    agb = booster.predict(xgb.DMatrix(arr, feature_names=order))  # tonnes per pixel
    carbon_per_pixel = _agb_to_carbon(agb, meta)                  # tonnes per pixel

    pixel_area_ha = float(meta.get("pixel_area_ha", 0.01))
    carbon_t_per_ha = float(np.mean(carbon_per_pixel)) / pixel_area_ha
    return round(carbon_t_per_ha, 1)
