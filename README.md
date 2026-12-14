---
title: Mau Carbon Watch
emoji: 🌲
colorFrom: green
colorTo: blue
sdk: docker
app_port: 7860
pinned: false
license: mit
---

# Mau Carbon Watch

Research prototype that compares above-ground carbon estimates across two periods in the
Mau Forest Complex. The demo illustrates the workflow with synthetic estimates. Live mode
uses monthly Sentinel-2 imagery and a separately supplied XGBoost model.

## Layout
```
backend/          FastAPI + Earth Engine + model inference (async job API)
  app/gee/        auth, monthly composites, vegetation indices (source of truth)
  app/model/      model loader + predict, carbon change & warning engine
  app/jobs/       in-process async job store + worker
  app/api/        routes
  app/reports/    PDF + Excel export
  config/         warning_thresholds.json
  boundaries/     block + complex GeoJSON (add your own — see README there)
frontend/         React + Vite + Tailwind (Prediction, Dashboard, Map, Report)
```

## Run the demo locally

The default demo uses synthetic carbon values. You can try it without an Earth Engine account, a trained model, or local boundary files.

Start the backend from the repository root. In PowerShell, use the virtual environment's Python directly.

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$env:DEMO_MODE = 'true'
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

On macOS or Linux, use `.venv/bin/python` and set `DEMO_MODE=true` in the backend process environment. The API docs are at <http://localhost:8000/docs>. The [health endpoint](http://localhost:8000/api/health) reports whether demo mode is active.

From the repository root in a second terminal, start the frontend with Node.js 22 and the version of pnpm pinned in `frontend/package.json`.

```sh
cd frontend
corepack pnpm install --frozen-lockfile
corepack pnpm dev
```

Open <http://localhost:5173>, choose a forest area and two date ranges, then submit a monitoring job to view the synthetic result.

## Use Earth Engine and a trained model

The public demo uses synthetic results. Supply a model and boundary data you have permission to use before running live predictions.

- Copy `.env.example` to `backend/.env`. Set `DEMO_MODE=false` and configure your Earth Engine project and service account locally.
- Add an XGBoost model and its metadata as described in [Model setup](backend/app/model/README.md).
- Add licensed GeoJSONs as described in [Boundary setup](backend/boundaries/README.md).
- Restart the backend from a fresh shell. Compare a known result against your training pipeline before using live estimates.

The API falls back to synthetic results if the Earth Engine configuration or model is missing. Check `demo_mode` at `/api/health` before interpreting the results.

## Deploy to Hugging Face Spaces (free, single service)

The `Dockerfile` builds the frontend and serves it from FastAPI on port 7860, so the
whole app runs as one container. It boots in DEMO mode (no GEE creds needed).

1. Create a **Docker** Space at <https://huggingface.co/new-space> (SDK: Docker, hardware:
   free CPU basic). Note its git URL, e.g. `https://huggingface.co/spaces/<user>/mau-carbon-watch`.
2. Push this repo to the Space:
   ```bash
   git remote add space https://huggingface.co/spaces/<user>/mau-carbon-watch
   git push space main
   ```
3. The Space builds the image and goes live at `https://<user>-mau-carbon-watch.hf.space`.

The YAML block at the top of this file is the Space config (SDK + port) that HF reads.
