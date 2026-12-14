"""True per-pixel carbon-change raster via GEE-native distillation of the XGBoost model.

The XGBoost model can't run inside Earth Engine, so to render a faithful per-pixel
carbon map we:
  1. sample the 7 index bands over the area (both months),
  2. score those samples with the real XGBoost model locally,
  3. train a GEE-native random-forest regressor on the (indices -> AGB) pairs.
The GEE model can then be applied per pixel in Earth Engine, distilling XGBoost onto
the exact feature distribution the composites produce. Carbon change = current − previous
per-pixel carbon density (t C/ha), served as XYZ tiles via getMapId.
"""
from app.model.predict import load_model, load_meta
from app.gee.indices import INDEX_ORDER
from app.gee.composites import monthly_median

# Diverging red→yellow→green ramp: red = carbon loss, green = gain.
_CHANGE_PALETTE = ["#d73027", "#fee08b", "#1a9850"]


def _sample_rows(composite, boundary, order, n):
    stack = composite.select(order)
    fc = stack.sample(
        region=boundary, scale=10, numPixels=int(n), dropNulls=True, geometries=False
    ).getInfo()
    return [
        [p[b] for b in order]
        for f in fc.get("features", [])
        if all((p := f["properties"]).get(b) is not None for b in order)
    ]


def carbon_change_tile_url(boundary, prev_start, prev_end, curr_start, curr_end,
                           n_train=1200, vspan=10.0) -> str:
    """XYZ tile URL for per-pixel carbon change (t C/ha), current − previous."""
    import ee
    import numpy as np
    import xgboost as xgb

    meta = load_meta()
    order = meta.get("feature_order", INDEX_ORDER)
    booster = load_model()
    cf = meta.get("carbon_factors", {"carbon_fraction": 0.47, "root_shoot": 0.24})
    # per-pixel AGB (tonnes) -> carbon density (t C/ha)
    density = cf["carbon_fraction"] * (1 + cf["root_shoot"]) / float(meta.get("pixel_area_ha", 0.01))

    prev_comp = monthly_median(boundary, prev_start, prev_end)
    curr_comp = monthly_median(boundary, curr_start, curr_end)

    # Sample both months so the distilled model covers the full index range it will see.
    rows = _sample_rows(prev_comp, boundary, order, n_train) + \
        _sample_rows(curr_comp, boundary, order, n_train)
    if not rows:
        raise ValueError("No valid Sentinel-2 pixels for this area/date (cloud or gap).")

    agb = booster.predict(xgb.DMatrix(np.asarray(rows, dtype=float), feature_names=order))

    train = ee.FeatureCollection([
        ee.Feature(None, {**{b: float(v) for b, v in zip(order, r)}, "agb": float(a)})
        for r, a in zip(rows, agb)
    ])
    clf = (
        ee.Classifier.smileRandomForest(numberOfTrees=100)
        .setOutputMode("REGRESSION")
        .train(train, "agb", order)
    )

    def carbon(comp):
        return comp.select(order).classify(clf).multiply(density)

    change = carbon(curr_comp).subtract(carbon(prev_comp)).clip(boundary)
    vis = {"min": -vspan, "max": vspan, "palette": _CHANGE_PALETTE}
    return change.getMapId(vis)["tile_fetcher"].url_format
