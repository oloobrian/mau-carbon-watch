"""XGBoost integration and matched-support carbon density comparison."""

import hashlib
import json
from dataclasses import dataclass
from functools import lru_cache
from math import isfinite
from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel, Field, ValidationError, field_validator

from app.config import get_settings
from app.errors import MonitoringError
from app.gee.composites import monthly_median, SAMPLING_SCALE_M
from app.gee.indices import INDEX_ORDER
from app.schemas import ComparisonCoverage, DateRange


class CarbonFactors(BaseModel):
    carbon_fraction: float = Field(gt=0, le=1)
    root_shoot: float = Field(ge=0, le=10)


class FeatureScaling(BaseModel):
    type: Literal["none"]


class ModelContract(BaseModel):
    model_type: Literal["xgboost"]
    model_file: str = "xgboost_model.json"
    model_version: str = Field(min_length=1, max_length=100)
    artifact_sha256: str = Field(pattern=r"^[0-9a-f]{64}$")
    feature_order: list[str]
    target: Literal["AGB_t"]
    target_unit: Literal["t biomass/pixel"]
    prediction_level: Literal["per_pixel"]
    cloud_mask: Literal["SCL"]
    reflectance_scale: Literal[10000]
    training_composite: Literal["monthly_median_S2_SR_HARMONIZED"]
    scaler: FeatureScaling
    rendvi_bands: tuple[Literal["B7"], Literal["B6"]]
    training_parity_verified: Literal[True]
    pixel_area_ha: Literal[0.01]
    sample_pixels: int = Field(default=5000, ge=2, le=20_000)
    carbon_factors: CarbonFactors

    @field_validator("feature_order")
    @classmethod
    def validate_order(cls, value: list[str]) -> list[str]:
        if value != INDEX_ORDER:
            raise ValueError("feature order must exactly match the maintained Sentinel-2 contract")
        return value

    @field_validator("model_file")
    @classmethod
    def validate_model_filename(cls, value: str) -> str:
        if not value.endswith(".json") or any(ch in value for ch in ("/", "\\", ":")):
            raise ValueError("model_file must be a local XGBoost JSON filename")
        return value


@dataclass(frozen=True)
class Comparison:
    previous: float
    current: float
    coverage: ComparisonCoverage
    previous_image: Any
    current_image: Any
    previous_rows: list[list[float]]
    current_rows: list[list[float]]
    previous_agb: Any
    current_agb: Any
    contract: ModelContract


@lru_cache
def load_meta() -> ModelContract:
    path = Path(get_settings().model_meta_path)
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(data, dict) and data.get("training_parity_verified") is not True:
            raise MonitoringError("Live inference requires confirmed parity with the model training workflow.")
        return ModelContract.model_validate(data)
    except FileNotFoundError:
        raise MonitoringError("Live mode requires an approved model feature contract.") from None
    except (OSError, ValidationError, ValueError):
        raise MonitoringError("The model feature contract is invalid or could not be read.") from None


@lru_cache
def load_model():
    import xgboost as xgb

    settings = get_settings()
    contract = load_meta()
    path = Path(settings.model_path) if settings.model_path else Path(settings.model_meta_path).parent / contract.model_file
    if path.suffix.lower() != ".json" or not path.is_file():
        raise MonitoringError("Live mode requires an approved XGBoost model in JSON format.")
    booster = xgb.Booster()
    try:
        model_bytes = path.read_bytes()
        if hashlib.sha256(model_bytes).hexdigest() != contract.artifact_sha256:
            raise MonitoringError("The XGBoost artifact checksum does not match the approved feature contract.")
        booster.load_model(bytearray(model_bytes))
    except (OSError, xgb.core.XGBoostError):
        raise MonitoringError("The XGBoost artifact could not be loaded.") from None
    if booster.feature_names != contract.feature_order or booster.num_features() != len(contract.feature_order):
        raise MonitoringError("The XGBoost artifact does not match the declared feature order.")
    return booster


def carbon_density_factor(contract: ModelContract) -> float:
    factors = contract.carbon_factors
    return (1 + factors.root_shoot) * factors.carbon_fraction / contract.pixel_area_ha


def demo_carbon(area_label: str, period: DateRange) -> float:
    identity = f"{area_label}|{period.start}|{period.end}"
    digest = hashlib.sha256(identity.encode()).hexdigest()
    return round(60 + (int(digest, 16) % 3500) / 100.0, 1)


def is_demo() -> bool:
    return get_settings().demo_mode


def paired_rows(features: list[dict], order: list[str]) -> tuple[list[list[float]], list[list[float]]]:
    previous, current = [], []
    current_names = [f"current_{name}" for name in order]
    for feature in features:
        properties = feature.get("properties") or {}
        before = [properties.get(name) for name in order]
        after = [properties.get(name) for name in current_names]
        if all(type(value) in (int, float) and isfinite(value) for value in before + after):
            previous.append(before)
            current.append(after)
    return previous, current


def compare(boundary, previous: DateRange, current: DateRange) -> Comparison:
    import numpy as np
    import xgboost as xgb

    contract = load_meta()
    model = load_model()
    order = contract.feature_order
    minimum = get_settings().minimum_paired_pixels
    if contract.sample_pixels < minimum:
        raise MonitoringError("The model sampling target is smaller than the configured minimum coverage.")
    before_image, before_scenes, projection = monthly_median(boundary, previous.start, previous.end, "previous")
    after_image, after_scenes, _ = monthly_median(boundary, current.start, current.end, "current")
    before = before_image.select(order)
    after = after_image.select(order)
    stack = before.addBands(after.rename([f"current_{name}" for name in order]))
    sample = stack.sample(
        region=boundary,
        projection=projection,
        scale=SAMPLING_SCALE_M,
        numPixels=contract.sample_pixels,
        seed=17,
        dropNulls=True,
        geometries=False,
        tileScale=2,
    ).getInfo()
    previous_rows, current_rows = paired_rows(sample.get("features", []), order)
    count = len(previous_rows)
    if count < minimum:
        raise MonitoringError(
            f"Only {count} paired clear pixels were available. At least {minimum} are needed "
            "to compare the periods. Review imagery coverage or choose different dates."
        )
    previous_agb = model.predict(xgb.DMatrix(np.asarray(previous_rows), feature_names=order))
    current_agb = model.predict(xgb.DMatrix(np.asarray(current_rows), feature_names=order))
    for predictions in (previous_agb, current_agb):
        if predictions.shape != (count,) or not np.isfinite(predictions).all() or (predictions < 0).any():
            raise MonitoringError("The XGBoost model returned invalid biomass estimates for this comparison.")
    factor = carbon_density_factor(contract)
    return Comparison(
        previous=float(previous_agb.mean()) * factor,
        current=float(current_agb.mean()) * factor,
        coverage=ComparisonCoverage(
            previous_scenes=before_scenes,
            current_scenes=after_scenes,
            paired_pixels=count,
            target_pixels=contract.sample_pixels,
            sampling_scale_m=SAMPLING_SCALE_M,
        ),
        previous_image=before,
        current_image=after,
        previous_rows=previous_rows,
        current_rows=current_rows,
        previous_agb=previous_agb,
        current_agb=current_agb,
        contract=contract,
    )
