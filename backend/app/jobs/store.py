"""In-process job store for the prototype.

Thread-safe enough for a single Uvicorn worker. For production, replace with Redis +
Celery/RQ (same Job shape) — see BUILD_PLAN.md Phase 1.
"""
import uuid
from threading import Lock
from app.schemas import Job, JobStatus

_jobs: dict[str, Job] = {}
_lock = Lock()


def create() -> Job:
    job = Job(id=uuid.uuid4().hex, status=JobStatus.pending)
    with _lock:
        _jobs[job.id] = job
    return job


def get(job_id: str) -> Job | None:
    with _lock:
        return _jobs.get(job_id)


def update(job_id: str, **fields) -> None:
    with _lock:
        job = _jobs.get(job_id)
        if not job:
            return
        _jobs[job_id] = job.model_copy(update=fields)
