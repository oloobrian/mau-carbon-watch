import re
from hmac import compare_digest
from fastapi import APIRouter, BackgroundTasks, HTTPException, Header
from fastapi.responses import Response
from app.schemas import MonitorRequest, Job, MonitorResult, Thresholds, FOREST_BLOCKS
from app.jobs import store, pipeline
from app.model.predict import is_demo
from app.model import carbon
from app.config import get_settings
from app.reports.export import to_xlsx, to_pdf

router = APIRouter(prefix="/api")


def _require_admin(token: str) -> None:
    admin = get_settings().admin_token
    if not admin:
        raise HTTPException(403, "Admin is disabled (no ADMIN_TOKEN configured on the server).")
    if not compare_digest(token.encode(), admin.encode()):
        raise HTTPException(401, "Invalid admin token.")


def _result_or_404(job_id: str) -> MonitorResult:
    job = store.get(job_id)
    if not job:
        raise HTTPException(404, "job not found")
    if job.result is None:
        raise HTTPException(409, "job has no result yet")
    return job.result


def _filename(r: MonitorResult, ext: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "_", r.area_label.lower()).strip("_")
    return f"mau_carbon_{slug}.{ext}"


@router.get("/health")
def health():
    return {"status": "ok", "demo_mode": is_demo()}


@router.get("/admin/status")
def admin_status():
    return {"admin_enabled": bool(get_settings().admin_token)}


@router.get("/admin/thresholds")
def get_thresholds():
    return carbon.get_thresholds()


@router.put("/admin/thresholds")
def put_thresholds(body: Thresholds, x_admin_token: str = Header(default="")):
    _require_admin(x_admin_token)
    return carbon.set_thresholds(body.model_dump())


@router.get("/blocks")
def blocks():
    return {"blocks": FOREST_BLOCKS, "entire_mau": "Entire Mau Forest Complex"}


@router.post("/monitor", response_model=Job)
def monitor(req: MonitorRequest, bg: BackgroundTasks):
    try:
        job = store.create()
    except store.JobCapacityError:
        raise HTTPException(
            503, "All monitoring slots are busy. Try again shortly.", headers={"Retry-After": "10"}
        ) from None
    bg.add_task(pipeline.run, job.id, req)
    return job


@router.get("/jobs/{job_id}", response_model=Job)
def get_job(job_id: str):
    job = store.get(job_id)
    if not job:
        raise HTTPException(404, "job not found")
    return job


@router.get("/jobs/{job_id}/report.xlsx")
def report_xlsx(job_id: str):
    r = _result_or_404(job_id)
    return Response(
        content=to_xlsx(r),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f'attachment; filename="{_filename(r, "xlsx")}"'},
    )


@router.get("/jobs/{job_id}/report.pdf")
def report_pdf(job_id: str):
    r = _result_or_404(job_id)
    try:
        pdf = to_pdf(r)
    except (ImportError, OSError):
        raise HTTPException(501, "PDF export is unavailable on this server. Excel export is available.") from None
    return Response(
        content=pdf,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{_filename(r, "pdf")}"'},
    )
