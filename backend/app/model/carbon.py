"""Carbon change + warning engine. Config-driven (config/warning_thresholds.json)."""
import json
import os
from math import isfinite
from pathlib import Path
from tempfile import NamedTemporaryFile

from app.config import get_settings
from app.errors import MonitoringError
from app.schemas import Thresholds, WarningLevel

MIN_BASELINE_T_C_HA = 0.01


def get_thresholds() -> dict:
    path = Path(get_settings().thresholds_path)
    return Thresholds.model_validate_json(path.read_text(encoding="utf-8")).model_dump()


def set_thresholds(data: dict) -> dict:
    """Replace the configuration atomically so readers see a complete document."""
    payload = Thresholds.model_validate(data).model_dump()
    path = Path(get_settings().thresholds_path)
    temporary = None
    try:
        with NamedTemporaryFile(mode="w", dir=path.parent, encoding="utf-8", delete=False) as output:
            temporary = Path(output.name)
            json.dump(payload, output, indent=2)
            output.write("\n")
        os.replace(temporary, path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)
    return payload


def classify(previous: float, current: float) -> dict:
    """Given two carbon values (t C/ha), return change, status, warning, action."""
    if not isfinite(previous) or not isfinite(current) or current < 0:
        raise MonitoringError("The model did not return usable carbon density estimates.")
    if previous < MIN_BASELINE_T_C_HA:
        raise MonitoringError("The previous estimate is too close to zero to classify a percentage change.")
    t = get_thresholds()
    change = current - previous
    pct = change / previous * 100.0
    stable = t["stable_band_pct"]

    if pct > stable:
        status, warning = "Gain", WarningLevel.green
    elif abs(pct) <= stable:
        status, warning = "Stable", WarningLevel.yellow
    else:
        # a loss beyond the stable band
        loss = abs(pct)
        status = "Loss"
        if loss >= t["severe_loss_pct"]:
            warning = WarningLevel.red
        elif loss >= t["moderate_loss_pct"]:
            warning = WarningLevel.orange
        else:
            warning = WarningLevel.yellow

    return {
        "carbon_change": round(change, 2),
        "percentage_change": round(pct, 2),
        "status": status,
        "warning": warning,
        "recommended_action": t["actions"][warning.value],
    }


def build_message(area_label: str, result: dict) -> str:
    if result["status"] == "Loss":
        return (
            f"{area_label}: potential carbon stock decline detected "
            f"({abs(result['percentage_change'])}% lower modeled carbon density). "
            "Field verification is recommended."
        )
    if result["status"] == "Gain":
        return f"{area_label}: modeled carbon density increased by {result['percentage_change']}%."
    return f"{area_label}: modeled carbon density is within the configured stable band."
