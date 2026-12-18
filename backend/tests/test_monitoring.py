from datetime import date, timedelta
from io import BytesIO
import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from openpyxl import load_workbook

from app.config import get_settings
from app.jobs import store
from app.main import app


REQUEST = {
    "area_type": "entire_mau",
    "previous_month": {"start": "2023-03-01", "end": "2023-03-31"},
    "current_month": {"start": "2023-04-01", "end": "2023-04-30"},
}


@pytest.fixture
def client(monkeypatch):
    def deny_gee():
        pytest.fail("Synthetic and missing-model tests must not contact Earth Engine")

    settings = get_settings()
    monkeypatch.setattr(settings, "demo_mode", True)
    monkeypatch.setattr(settings, "admin_token", "")
    monkeypatch.setattr("app.jobs.pipeline.init_ee", deny_gee)
    monkeypatch.setattr(store, "_jobs", {})
    with TestClient(app) as test_client:
        yield test_client


@pytest.mark.parametrize("overrides", [
    {"previous_month": {"start": "2016-01-01", "end": "2016-01-31"}},
    {"previous_month": {"start": "2023-03-02", "end": "2023-03-01"}},
    {"previous_month": {"start": "2023-03-01", "end": "2023-04-01"}},
    {"current_month": {"start": "2023-03-31", "end": "2023-04-29"}},
    {"current_month": {"start": "2023-01-01", "end": "2023-01-31"}},
    {"current_month": {"start": str(date.today()), "end": str(date.today() + timedelta(days=2))}},
    {"area_type": "block", "block": "Unlisted forest"},
    {"model_choice": "random_forest"},
])
def test_invalid_monitor_requests(client, overrides):
    assert client.post("/api/monitor", json={**REQUEST, **overrides}).status_code == 422


def test_demo_and_excel_use_synthetic_mode(client):
    start = client.post("/api/monitor", json={
        **REQUEST, "previous_month": {"start": "2023-03-31", "end": "2023-03-31"}
    })
    assert start.status_code == 200
    job_id = start.json()["id"]
    job = client.get(f"/api/jobs/{job_id}").json()
    assert job["status"] == "done"
    assert job["result"]["demo"] is True
    assert job["result"]["bounds"] is None
    assert job["result"]["coverage"] is None
    assert job["result"]["previous_period"]["end"] == "2023-03-31"
    report = client.get(f"/api/jobs/{job_id}/report.xlsx")
    workbook = load_workbook(BytesIO(report.content), data_only=False)
    assert ("Data mode", "Synthetic demonstration") in list(workbook.active.values)


def test_explicit_live_mode_never_falls_back(client, monkeypatch, tmp_path):
    from app.model.predict import load_meta, load_model

    load_meta.cache_clear()
    load_model.cache_clear()
    monkeypatch.setattr(get_settings(), "demo_mode", False)
    monkeypatch.setattr(get_settings(), "model_meta_path", str(tmp_path / "unavailable.json"))
    assert client.get("/api/health").json()["demo_mode"] is False
    job_id = client.post("/api/monitor", json=REQUEST).json()["id"]
    job = client.get(f"/api/jobs/{job_id}").json()
    assert job["status"] == "error"
    assert job["result"] is None
    assert "approved model feature contract" in job["error"]


def test_busy_job_limit(client, monkeypatch):
    monkeypatch.setattr(get_settings(), "max_active_jobs", 1)
    store.create()
    response = client.post("/api/monitor", json=REQUEST)
    assert response.status_code == 503
    assert response.headers["Retry-After"] == "10"


def test_terminal_jobs_expire(client, monkeypatch):
    monkeypatch.setattr(store, "monotonic", lambda: 100.0)
    job = store.create()
    store.update(job.id, status="done")
    monkeypatch.setattr(store, "monotonic", lambda: 100.0 + get_settings().job_retention_seconds)
    assert client.get(f"/api/jobs/{job.id}").status_code == 404


def test_admin_disabled(client):
    assert client.put("/api/admin/thresholds", json={
        "stable_band_pct": 2, "moderate_loss_pct": 5, "severe_loss_pct": 15,
        "actions": {name: "Review the evidence." for name in ("green", "yellow", "orange", "red")},
    }).status_code == 403

def test_shared_synthetic_fixture_matches_backend(client):
    fixture_path = Path(__file__).resolve().parents[2] / "data" / "samples" / "synthetic-comparisons.json"
    fixture = json.loads(fixture_path.read_text(encoding="utf-8"))
    for case in fixture["cases"]:
        job_id = client.post("/api/monitor", json=case["request"]).json()["id"]
        result = client.get(f"/api/jobs/{job_id}").json()["result"]
        for key, value in case["expected"].items():
            assert result[key] == value
