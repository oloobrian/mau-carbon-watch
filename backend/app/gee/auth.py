"""Initialize Earth Engine once per process with explicitly configured credentials."""

import logging
from threading import Lock

from app.config import get_settings

_logger = logging.getLogger(__name__)
_lock = Lock()
_initialized = False


def init_ee() -> bool:
    global _initialized

    with _lock:
        if _initialized:
            return True
        settings = get_settings()
        if not settings.gee_project or not settings.gee_service_account:
            return False
        if not (settings.gee_key_json or settings.gee_key_file):
            return False
        try:
            import ee

            if settings.gee_key_json:
                credentials = ee.ServiceAccountCredentials(
                    settings.gee_service_account, key_data=settings.gee_key_json
                )
            else:
                credentials = ee.ServiceAccountCredentials(
                    settings.gee_service_account, settings.gee_key_file
                )
            ee.data.setDeadline(settings.gee_timeout_seconds * 1000)
            ee.Initialize(credentials, project=settings.gee_project)
        except Exception as exc:
            _logger.error("Earth Engine initialization failed (%s)", type(exc).__name__)
            return False
        _initialized = True
        return True
