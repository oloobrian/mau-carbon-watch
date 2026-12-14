from functools import lru_cache
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # Google Earth Engine
    gee_project: str = ""
    gee_service_account: str = ""            # service account email
    gee_key_file: str = ""                   # path to service-account JSON key (local dev)
    gee_key_json: str = ""                   # inline service-account JSON (e.g. HF Spaces secret)
    # When True (or when creds/model are missing) the API returns synthetic values
    # so the UI can be developed without GEE access. See app/model/predict.py.
    demo_mode: bool = True

    # Model
    model_path: str = str(BACKEND_DIR / "app" / "model" / "carbon_model.pkl")
    model_meta_path: str = str(BACKEND_DIR / "app" / "model" / "model_meta.json")

    # Config + data
    thresholds_path: str = str(BACKEND_DIR / "config" / "warning_thresholds.json")
    boundaries_dir: str = str(BACKEND_DIR / "boundaries")

    cors_origins: str = "http://localhost:5173"

    # Admin — token required to edit warning thresholds. Empty disables admin writes.
    admin_token: str = ""


@lru_cache
def get_settings() -> Settings:
    return Settings()
