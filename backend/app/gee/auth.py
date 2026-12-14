"""Earth Engine initialization via service account.

The backend authenticates non-interactively with a service-account key so it can run
headless. For local notebook exploration you can instead use `ee.Authenticate()`.
"""
from app.config import get_settings

_initialized = False


def init_ee() -> bool:
    """Initialize Earth Engine. Returns True on success, False if creds are missing.

    Never raises on missing creds so the app can boot in DEMO mode.
    """
    global _initialized
    import ee
    if _initialized:
        return True
    s = get_settings()
    if not s.gee_project or not s.gee_service_account:
        return False
    # Prefer an inline JSON key (GEE_KEY_JSON secret, e.g. on Hugging Face Spaces where
    # there is no writable key file); fall back to a key file path for local dev.
    if s.gee_key_json:
        creds = ee.ServiceAccountCredentials(s.gee_service_account, key_data=s.gee_key_json)
    elif s.gee_key_file:
        creds = ee.ServiceAccountCredentials(s.gee_service_account, s.gee_key_file)
    else:
        return False
    try:
        ee.Initialize(creds, project=s.gee_project)
        _initialized = True
        return True
    except Exception as exc:  # noqa: BLE001
        print(f"[gee] init failed, falling back to DEMO mode: {exc}")
        return False
