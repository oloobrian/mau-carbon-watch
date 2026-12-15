"""Bounded process-local job storage for a single API worker."""

import uuid
from dataclasses import dataclass
from threading import Lock
from time import monotonic

from app.config import get_settings
from app.schemas import Job, JobStatus

MAX_RETAINED_JOBS = 128


class JobCapacityError(Exception):
    """All configured monitoring slots are occupied."""


@dataclass
class Entry:
    job: Job
    expires_at: float | None = None


_jobs: dict[str, Entry] = {}
_lock = Lock()


def create() -> Job:
    with _lock:
        now = monotonic()
        for job_id, entry in list(_jobs.items()):
            if entry.expires_at is not None and entry.expires_at <= now:
                del _jobs[job_id]
        if sum(entry.expires_at is None for entry in _jobs.values()) >= get_settings().max_active_jobs:
            raise JobCapacityError
        if len(_jobs) >= MAX_RETAINED_JOBS:
            oldest_finished = next(job_id for job_id, entry in _jobs.items() if entry.expires_at is not None)
            del _jobs[oldest_finished]
        job = Job(id=uuid.uuid4().hex, status=JobStatus.pending)
        _jobs[job.id] = Entry(job)
        return job


def get(job_id: str) -> Job | None:
    with _lock:
        entry = _jobs.get(job_id)
        if entry is None:
            return None
        if entry.expires_at is not None and entry.expires_at <= monotonic():
            del _jobs[job_id]
            return None
        return entry.job


def update(job_id: str, **fields) -> None:
    with _lock:
        entry = _jobs.get(job_id)
        if entry is None:
            return
        entry.job = entry.job.model_copy(update=fields)
        if entry.job.status in (JobStatus.done, JobStatus.error) and entry.expires_at is None:
            entry.expires_at = monotonic() + get_settings().job_retention_seconds
