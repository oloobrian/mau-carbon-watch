"""The monitoring pipeline, run in the background per job."""
from app.schemas import MonitorRequest, MonitorResult, JobStatus, AreaType
from app.jobs import store
from app.gee.auth import init_ee
from app.gee.boundaries import to_ee_geometry, bounds_latlng
from app.model.predict import predict_carbon, is_demo
from app.model.carbon import classify, build_message


def _area_label(req: MonitorRequest) -> str:
    return "Entire Mau Forest Complex" if req.area_type == AreaType.entire_mau else req.block


def run(job_id: str, req: MonitorRequest) -> None:
    try:
        label = _area_label(req)
        demo = is_demo()

        boundary = None
        if not demo:
            init_ee()
            boundary = to_ee_geometry(req.area_type.value, req.block)
            if boundary is None:
                raise ValueError(
                    f"Missing boundary GeoJSON for '{label}'. Add it to backend/boundaries/."
                )

        store.update(job_id, status=JobStatus.running, stage="fetching Sentinel-2 (previous month)")
        prev = predict_carbon(label, boundary, str(req.previous_month.start), str(req.previous_month.end))

        store.update(job_id, stage="fetching Sentinel-2 (current month)")
        curr = predict_carbon(label, boundary, str(req.current_month.start), str(req.current_month.end))

        store.update(job_id, stage="running carbon model & comparison")
        c = classify(prev, curr)

        tile_url = None
        if not demo:
            store.update(job_id, stage="rendering carbon-change map")
            from app.gee.raster import carbon_change_tile_url
            tile_url = carbon_change_tile_url(
                boundary,
                str(req.previous_month.start), str(req.previous_month.end),
                str(req.current_month.start), str(req.current_month.end),
            )

        result = MonitorResult(
            area_label=label,
            previous_carbon=prev,
            current_carbon=curr,
            carbon_change=c["carbon_change"],
            percentage_change=c["percentage_change"],
            status=c["status"],
            warning=c["warning"],
            recommended_action=c["recommended_action"],
            message=build_message(label, c),
            map_tile_url=tile_url,  # NDVI-change proxy raster (ee getMapId); None in DEMO
            bounds=bounds_latlng(req.area_type.value, req.block),  # for map fit-zoom
            demo=demo,
        )
        store.update(job_id, status=JobStatus.done, stage="done", result=result)
    except Exception as exc:  # noqa: BLE001
        store.update(job_id, status=JobStatus.error, stage="error", error=str(exc))
