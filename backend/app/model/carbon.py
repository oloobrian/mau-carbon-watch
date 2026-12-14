"""Carbon change + warning engine. Config-driven (config/warning_thresholds.json)."""
import json
from functools import lru_cache
from app.config import get_settings
from app.schemas import WarningLevel


@lru_cache
def _thresholds() -> dict:
    return json.loads(open(get_settings().thresholds_path).read())


def get_thresholds() -> dict:
    """Current thresholds config (cached)."""
    return _thresholds()


def set_thresholds(data: dict) -> dict:
    """Persist new thresholds to the config file and refresh the cache."""
    payload = {"_comment": "Thresholds on monthly percentage change in carbon stock. Edit via Admin.", **data}
    with open(get_settings().thresholds_path, "w") as f:
        json.dump(payload, f, indent=2)
    _thresholds.cache_clear()
    return get_thresholds()


def classify(previous: float, current: float) -> dict:
    """Given two carbon values (t C/ha), return change, status, warning, action."""
    t = _thresholds()
    change = current - previous
    pct = (change / previous * 100.0) if previous else 0.0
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
    w = result["warning"].value
    if w == "red":
        return (
            f"Red Warning: Carbon loss detected in {area_label}. Predicted carbon stock "
            f"declined {abs(result['percentage_change'])}% vs. the previous month. "
            f"Immediate field inspection recommended. Possible causes: logging, fire, "
            f"grazing, encroachment, or canopy degradation."
        )
    if result["status"] == "Gain":
        return f"{area_label}: carbon gain of {result['percentage_change']}% this month."
    return f"{area_label}: {result['status'].lower()} ({result['percentage_change']}%)."
