from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from app.config import get_settings
from app.api.routes import router

settings = get_settings()
app = FastAPI(title="Mau Carbon Watch API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in settings.cors_origins.split(",")],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)


# Serve the built frontend as a single service (used by the Docker / Hugging Face
# Spaces deploy). In local dev this directory doesn't exist, so we fall back to a
# JSON root and rely on the Vite dev server + /api proxy instead.
FRONTEND_DIR = (Path(__file__).resolve().parent.parent / "static").resolve()

if FRONTEND_DIR.is_dir():
    app.mount("/assets", StaticFiles(directory=FRONTEND_DIR / "assets"), name="assets")

    @app.get("/{full_path:path}")
    def spa(full_path: str):
        # Serve real static files (favicon, etc.); otherwise return index.html so
        # client-side routes like /dashboard, /map, /report work on refresh.
        try:
            candidate = (FRONTEND_DIR / full_path).resolve()
        except (OSError, RuntimeError, ValueError):
            raise HTTPException(status_code=404, detail="File not found") from None
        if not candidate.is_relative_to(FRONTEND_DIR):
            raise HTTPException(status_code=404, detail="File not found")
        if candidate.is_file():
            return FileResponse(candidate)
        return FileResponse(FRONTEND_DIR / "index.html")
else:
    @app.get("/")
    def root():
        return {"service": "Mau Carbon Watch", "docs": "/docs"}
