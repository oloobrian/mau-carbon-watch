# ---- Stage 1: build the React/Vite frontend ----
FROM node:22-slim AS frontend
WORKDIR /app/frontend
# Use the pnpm version pinned in package.json's "packageManager" field and don't
# block on the corepack download prompt during the non-interactive build.
ENV COREPACK_ENABLE_DOWNLOAD_PROMPT=0
RUN corepack enable
COPY frontend/package.json frontend/pnpm-lock.yaml ./
RUN pnpm install --frozen-lockfile
COPY frontend/ ./
COPY backend/config/warning_thresholds.json /app/backend/config/warning_thresholds.json
RUN pnpm build

# ---- Stage 2: Python backend runtime ----
FROM python:3.11-slim
ENV PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    DEMO_MODE=true

# Native libraries WeasyPrint needs for PDF report export (Pango/Cairo/GDK-Pixbuf).
RUN apt-get update && apt-get install -y --no-install-recommends \
        libpango-1.0-0 libpangoft2-1.0-0 libharfbuzz-subset0 \
        libcairo2 libgdk-pixbuf-2.0-0 libffi8 fonts-dejavu \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY backend/requirements.txt backend/constraints.txt ./backend/
RUN pip install --upgrade 'pip>=26.2' 'setuptools>=84.1.0' && pip install -r backend/requirements.txt

COPY backend/ ./backend/
# Built frontend is served by FastAPI from backend/static (see app/main.py).
COPY --from=frontend /app/frontend/dist ./backend/static
RUN chown -R 10001:10001 /app/backend/config
USER 10001:10001

WORKDIR /app/backend
# Hugging Face Spaces expects the app on port 7860.
EXPOSE 7860
HEALTHCHECK --interval=30s --timeout=5s CMD ["python", "-c", "from urllib.request import urlopen; urlopen('http://127.0.0.1:7860/api/health', timeout=3).close()"]
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "7860"]
