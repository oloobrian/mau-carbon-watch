"""Run a synthetic or live monitoring comparison in a background job."""

import logging

from app.errors import MonitoringError
from app.gee.auth import init_ee
from app.gee.boundaries import load_boundary
from app.jobs import store
from app.model.carbon import build_message, classify
from app.model.predict import compare, demo_carbon, is_demo, load_model
from app.schemas import AreaType, JobStatus, MonitorRequest, MonitorResult

_logger = logging.getLogger(__name__)


def run(job_id: str, req: MonitorRequest) -> None:
    store.update(job_id, status=JobStatus.running, stage="preparing comparison")
    try:
        demo = is_demo()
        label = req.block if req.area_type == AreaType.block else "Entire Mau Forest Complex"
        previous, current = req.previous_month, req.current_month
        bounds = coverage = tile_url = None
        if demo:
            before, after = demo_carbon(label, previous), demo_carbon(label, current)
            change = classify(before, after)
        else:
            load_model()
            authorized = load_boundary(req.area_type.value, req.block)
            if authorized is None:
                raise MonitoringError("An approved GeoJSON boundary is required for the selected area.")
            geometry, bounds = authorized
            if not init_ee():
                raise MonitoringError("Earth Engine is unavailable. Check the live-mode configuration.")
            import ee

            boundary = ee.Geometry(geometry)
            store.update(job_id, stage="comparing paired Sentinel-2 pixels")
            comparison = compare(boundary, previous, current)
            before, after, coverage = comparison.previous, comparison.current, comparison.coverage
            change = classify(before, after)
            store.update(job_id, stage="preparing approximate change map")
            try:
                from app.gee.raster import carbon_change_tile_url

                tile_url = carbon_change_tile_url(boundary, comparison)
            except Exception as exc:
                _logger.warning("Surrogate map unavailable for job %s (%s)", job_id, type(exc).__name__)
        result = MonitorResult(
            area_label=label,
            previous_carbon=round(before, 2),
            current_carbon=round(after, 2),
            message=build_message(label, change),
            map_tile_url=tile_url,
            map_method="random_forest_surrogate" if tile_url else None,
            bounds=bounds,
            demo=demo,
            previous_period=previous,
            current_period=current,
            coverage=coverage,
            **change,
        )
        store.update(job_id, status=JobStatus.done, stage="done", result=result)
    except MonitoringError as exc:
        store.update(job_id, status=JobStatus.error, stage="error", error=str(exc))
    except Exception as exc:
        _logger.error("Monitoring job %s failed (%s)", job_id, type(exc).__name__)
        store.update(
            job_id,
            status=JobStatus.error,
            stage="error",
            error="The monitoring job could not complete. Check service availability or try again.",
        )
