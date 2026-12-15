from functools import lru_cache
from pathlib import Path
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # Google Earth Engine
    gee_project: str = ""
    gee_service_account: str = ""            # service account email
    gee_key_file: str = ""                   # path to service-account JSON key (local dev)
    gee_key_json: str = ""                   # inline service-account JSON (e.g. HF Spaces secret)
    demo_mode: bool = True
    gee_timeout_seconds: int = Field(default=90, ge=5, le=300)
    minimum_paired_pixels: int = Field(default=100, ge=2, le=5000)
    max_active_jobs: int = Field(default=2, ge=1, le=16)
    job_retention_seconds: int = Field(default=3600, ge=60, le=86400)

    # Model
    model_path: str = ""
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
