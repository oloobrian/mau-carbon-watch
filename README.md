![Mau Carbon Watch banner](assets/banner.svg)

# Mau Carbon Watch

Mau Carbon Watch is a research software prototype for comparing modeled forest carbon density across two observation periods in Kenya's Mau Forest Complex. The public demo uses deterministic synthetic data to show the monitoring, warning, and reporting workflow.

Choose the whole complex or one of six application regions. The app reports density in tonnes of carbon per hectare, with indicative warnings and suggestions for imagery review or field verification.

![Actual dashboard from the synthetic demo](assets/synthetic-dashboard.png)

## What the app supports

- Area selection, inclusive date ranges, monitoring status, and results.
- Density comparisons, relative change, warning levels, and Excel and PDF reports.
- Leaflet basemaps and an approximate Random Forest change overlay when an authorized live run can produce it.
- Token-gated threshold configuration.

```mermaid
flowchart LR
  R["Region and two periods"] --> J["Monitoring job"]
  J --> D["Synthetic comparison"]
  J --> S["Authorized Sentinel-2 workflow"]
  S --> X["XGBoost on paired usable pixels"]
  X --> M["Approximate Random Forest overlay"]
  D --> O["Dashboard and reports"]
  X --> O
```

See the [monitoring methodology](docs/monitoring.md) and [feature contract](docs/feature-contract.md) for formulas, assumptions, spatial coverage, and interpretation limits.

## Run the demo

Use Python 3.11 and Node.js 22. Start the API in a PowerShell terminal from the repository root:

```powershell
cd backend
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

In a second terminal at the repository root:

```sh
cd frontend
corepack pnpm install --frozen-lockfile
corepack pnpm dev
```

Open <http://localhost:5173>. The API reference is at <http://localhost:8000/docs>. On macOS or Linux, use `python3.11` and `.venv/bin/python`. See [deployment](docs/deployment.md) for configuration, containers, and native PDF dependencies.

## Repository map

| Path | Purpose |
| --- | --- |
| `backend/app/` | FastAPI endpoints, bounded monitoring jobs, Earth Engine processing, XGBoost integration, and export generation |
| `frontend/` | React, JavaScript, Vite, Tailwind CSS, and Leaflet |
| `backend/tests/`, `.github/workflows/` | Synthetic and mocked backend checks and frontend build verification |
| `docs/`, `data/` | Software documentation, feature contract, and a synthetic data schema |

### Tests

Run `python -m pip install -r requirements-dev.txt` and `python -m pytest -q` from `backend/`. Run `corepack pnpm build` from `frontend/`.

## Interpretation and licensing

The software supports exploratory monitoring. Confirm comparison quality and corroborate potential declines before using them in operational decisions. A change between modeled density estimates does not establish a sequestration rate or a verified emissions outcome. The overlay is a display approximation.

Live inference requires separately authorized geometries, credentials, model artifacts, and confirmed training parity. The [MIT license](LICENSE) applies to the software. Input data and supplied models retain their own licensing and access terms.
