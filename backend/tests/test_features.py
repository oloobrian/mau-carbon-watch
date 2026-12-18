from datetime import date
import hashlib
import json
from unittest.mock import MagicMock

import numpy as np
import pytest
import xgboost as xgb

from app.config import get_settings
from app.errors import MonitoringError
from app.gee import boundaries, composites
from app.gee.indices import INDEX_ORDER, add_indices
from app.model import predict
from app.schemas import DateRange


def declared_contract():
    return {
        "model_type": "xgboost", "model_file": "toy.json", "model_version": "synthetic-test-v1",
        "artifact_sha256": "0" * 64,
        "feature_order": INDEX_ORDER, "target": "AGB_t", "target_unit": "t biomass/pixel",
        "prediction_level": "per_pixel", "pixel_area_ha": 0.01,
        "cloud_mask": "SCL", "reflectance_scale": 10000,
        "training_composite": "monthly_median_S2_SR_HARMONIZED", "scaler": {"type": "none"},
        "rendvi_bands": ["B7", "B6"], "training_parity_verified": True,
        "carbon_factors": {"carbon_fraction": 0.47, "root_shoot": 0.24},
    }


def test_index_implementation_keeps_the_reviewed_formula_and_order():
    image = MagicMock()
    image.select.side_effect = lambda name: name
    add_indices(image)
    assert [call.args[0] for call in image.normalizedDifference.call_args_list] == [
        ["B8", "B4"], ["B8", "B11"], ["B8", "B12"], ["B7", "B6"],
    ]
    expressions = [call.args[0] for call in image.expression.call_args_list]
    assert expressions == [
        "2.5 * ((NIR - RED) / (NIR + 6*RED - 7.5*BLUE + 1))",
        "((NIR - RED) / (NIR + RED + L)) * (1 + L)",
        "(NIR / REDEDGE) - 1",
    ]
    evi, savi, cire = [call.args[1] for call in image.expression.call_args_list]
    assert evi == {"NIR": "B8", "RED": "B4", "BLUE": "B2"}
    assert savi == {"NIR": "B8", "RED": "B4", "L": 0.5}
    assert cire == {"NIR": "B8", "REDEDGE": "B5"}


def test_contract_validates_order_units_and_preprocessing():
    assert predict.carbon_density_factor(predict.ModelContract.model_validate(declared_contract())) == pytest.approx(58.28)
    for conflict in (
        {"feature_order": INDEX_ORDER[::-1]}, {"rendvi_bands": ["B8", "B5"]},
        {"prediction_level": "regional_mean"}, {"training_parity_verified": False},
        {"target_unit": "t C/ha"}, {"target_unit": "t biomass/ha"},
        {"pixel_area_ha": 1}, {"artifact_sha256": "unverified"},
        {"reflectance_scale": 1}, {"scaler": {"type": "standard"}},
    ):
        with pytest.raises(ValueError):
            predict.ModelContract.model_validate({**declared_contract(), **conflict})


@pytest.mark.parametrize("reverse_order, wrong_hash", [(False, False), (True, False), (False, True)])
def test_synthetic_booster_feature_names(tmp_path, monkeypatch, reverse_order, wrong_hash):
    metadata = tmp_path / "model_meta.json"
    monkeypatch.setattr(get_settings(), "model_meta_path", str(metadata))
    monkeypatch.setattr(get_settings(), "model_path", "")
    predict.load_meta.cache_clear()
    predict.load_model.cache_clear()
    order = INDEX_ORDER[::-1] if reverse_order else INDEX_ORDER
    matrix = xgb.DMatrix(np.ones((2, 7)), label=[1, 1], feature_names=order)
    model = xgb.train({"nthread": 1}, matrix, num_boost_round=1)
    artifact = tmp_path / "toy.json"
    model.save_model(artifact)
    contract = declared_contract()
    if not wrong_hash:
        contract["artifact_sha256"] = hashlib.sha256(artifact.read_bytes()).hexdigest()
    metadata.write_text(json.dumps(contract), encoding="utf-8")
    try:
        if wrong_hash:
            with pytest.raises(MonitoringError, match="checksum"):
                predict.load_model()
        elif reverse_order:
            with pytest.raises(MonitoringError, match="feature order"):
                predict.load_model()
        else:
            assert predict.load_model().feature_names == INDEX_ORDER
    finally:
        predict.load_model.cache_clear()
        predict.load_meta.cache_clear()


def test_biomass_mass_and_density_conversion():
    contract = predict.ModelContract.model_validate(declared_contract())
    agb_tonnes = 1.0
    total_biomass = agb_tonnes * (1 + contract.carbon_factors.root_shoot)
    carbon_tonnes = total_biomass * contract.carbon_factors.carbon_fraction
    assert carbon_tonnes == pytest.approx(0.5828)
    assert agb_tonnes * predict.carbon_density_factor(contract) == pytest.approx(58.28)
    assert carbon_tonnes * 44 / 12 == pytest.approx(2.136933333)


def test_unreviewed_metadata_cannot_activate_live_mode(tmp_path, monkeypatch):
    path = tmp_path / "metadata.json"
    data = declared_contract()
    del data["training_parity_verified"]
    path.write_text(json.dumps(data), encoding="utf-8")
    monkeypatch.setattr(get_settings(), "model_meta_path", str(path))
    predict.load_meta.cache_clear()
    with pytest.raises(MonitoringError, match="confirmed parity"):
        predict.load_meta()
    predict.load_meta.cache_clear()


def fake_pixel(value):
    return {"properties": {**dict.fromkeys(INDEX_ORDER, value), **dict.fromkeys([f"current_{k}" for k in INDEX_ORDER], value + 1)}}


def test_paired_rows_skip_both_periods_when_one_value_is_missing():
    bad = fake_pixel(4)
    bad["properties"]["current_NBR"] = None
    assert predict.paired_rows([fake_pixel(2), bad, fake_pixel(6)], INDEX_ORDER) == (
        [[2] * 7, [6] * 7], [[3] * 7, [7] * 7]
    )


def test_mocked_live_scores_same_pixels_and_reports_support(monkeypatch):
    before, after, model = MagicMock(), MagicMock(), MagicMock()
    contract = predict.ModelContract.model_validate(declared_contract())
    model.predict.side_effect = [np.asarray([1.0, 2.0]), np.asarray([2.0, 4.0])]
    monkeypatch.setattr(predict, "load_meta", lambda: contract)
    monkeypatch.setattr(predict, "load_model", lambda: model)
    monkeypatch.setattr(get_settings(), "minimum_paired_pixels", 2)
    grid = object()
    provider = MagicMock(side_effect=[(before, 4, grid), (after, 3, object())])
    monkeypatch.setattr(predict, "monthly_median", provider)
    sampler = before.select.return_value.addBands.return_value.sample
    sampler.return_value.getInfo.return_value = {"features": [fake_pixel(1), fake_pixel(2)]}
    earlier = DateRange(start=date(2023, 3, 1), end=date(2023, 3, 31))
    later = DateRange(start=date(2023, 4, 1), end=date(2023, 4, 30))
    result = predict.compare("boundary", earlier, later)
    assert result.previous == pytest.approx(87.42)
    assert result.current == pytest.approx(174.84)
    assert result.coverage.paired_pixels == 2
    assert result.coverage.previous_scenes == 4
    assert sampler.call_args.kwargs["projection"] is grid
    assert sampler.call_args.kwargs["dropNulls"] is True
    provider.side_effect = [(before, 4, grid), (after, 3, object())]
    sampler.return_value.getInfo.return_value = {"features": [fake_pixel(1)]}
    with pytest.raises(MonitoringError, match="Only 1 paired"):
        predict.compare("boundary", earlier, later)


def test_empty_collection_is_rejected_and_end_date_is_inclusive(monkeypatch):
    source = MagicMock()
    collection = source.return_value.filterBounds.return_value.filterDate.return_value.filter.return_value
    collection.size.return_value.getInfo.return_value = 0
    monkeypatch.setattr("ee.ImageCollection", source)
    monkeypatch.setattr("ee.Filter.lt", lambda *args: args)
    with pytest.raises(MonitoringError, match="No Sentinel-2 scenes"):
        composites.monthly_median("boundary", date(2023, 3, 1), date(2023, 3, 31), "previous")
    source.return_value.filterBounds.return_value.filterDate.assert_called_once_with("2023-03-01", "2023-04-01")
    collection.map.assert_not_called()


def test_all_polygon_parts_are_retained(tmp_path, monkeypatch):
    monkeypatch.setattr(get_settings(), "boundaries_dir", str(tmp_path))
    shapes = []
    for x in (1, 4):
        shapes.append({"type": "Feature", "geometry": {
            "type": "Polygon", "coordinates": [[[x, 0], [x + 1, 0], [x + 1, 1], [x, 0]]],
        }})
    (tmp_path / "entire_mau.geojson").write_text(json.dumps({
        "type": "FeatureCollection", "features": shapes,
    }), encoding="utf-8")
    geometry, bounds = boundaries.load_boundary("entire_mau", None)
    assert geometry["type"] == "MultiPolygon"
    assert len(geometry["coordinates"]) == 2
    assert bounds == [[0, 1], [1, 5]]


def test_overlapping_boundary_components_are_rejected(tmp_path, monkeypatch):
    monkeypatch.setattr(get_settings(), "boundaries_dir", str(tmp_path))
    polygons = [
        [[[0, 0], [2, 0], [2, 2], [0, 2], [0, 0]]],
        [[[1, 1], [3, 1], [3, 3], [1, 3], [1, 1]]],
    ]
    (tmp_path / "entire_mau.geojson").write_text(json.dumps({
        "type": "MultiPolygon", "coordinates": polygons,
    }), encoding="utf-8")
    with pytest.raises(MonitoringError, match="invalid polygon topology"):
        boundaries.load_boundary("entire_mau", None)
