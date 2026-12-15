import pytest

from app.errors import MonitoringError
from app.model.carbon import build_message, classify, get_thresholds, set_thresholds


@pytest.mark.parametrize(("current", "status", "warning"), [
    (102, "Stable", "yellow"),
    (103, "Gain", "green"),
    (98, "Stable", "yellow"),
    (97, "Loss", "yellow"),
    (95, "Loss", "orange"),
    (85, "Loss", "red"),
])
def test_threshold_boundaries(current, status, warning):
    result = classify(100, current)
    assert result["status"] == status
    assert result["warning"] == warning
    assert result["percentage_change"] == current - 100


@pytest.mark.parametrize(("previous", "current"), [(0, 40), (0.001, 40), (float("nan"), 40), (50, -1)])
def test_unusable_baseline_or_prediction_has_no_warning(previous, current):
    with pytest.raises(MonitoringError):
        classify(previous, current)


def test_warning_calls_for_verification():
    result = classify(100, 80)
    message = build_message("Example area", result)
    assert "Field verification is recommended" in message
    assert all(word not in message for word in ("logging", "grazing", "fire"))


def test_config_update_is_validated_and_replaces_file(tmp_path, monkeypatch):
    from app.config import get_settings

    path = tmp_path / "thresholds.json"
    monkeypatch.setattr(get_settings(), "thresholds_path", str(path))
    values = {
        "stable_band_pct": 3, "moderate_loss_pct": 6, "severe_loss_pct": 20,
        "actions": {label: "Review imagery." for label in ("green", "yellow", "orange", "red")},
    }
    set_thresholds(values)
    assert get_thresholds() == values
    with pytest.raises(ValueError):
        set_thresholds({**values, "moderate_loss_pct": 2})
    assert get_thresholds() == values
