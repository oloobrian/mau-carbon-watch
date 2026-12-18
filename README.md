![Mau Carbon Watch banner](assets/banner.svg)

# Mau Carbon Watch

[**Open the live synthetic demonstration**](https://oloobrian.github.io/mau-carbon-watch/) · [Deployment and limitations](docs/deployment.md#public-synthetic-deployment)

Mau Carbon Watch is a research software prototype for comparing modeled forest carbon density across two observation periods in Kenya's Mau Forest Complex using satellite remote sensing, geospatial processing and machine learning. It translates technical research workflows into an interactive monitoring and decision-support application.

![Python 3.11](https://img.shields.io/badge/Python-3.11-334155?logo=python&logoColor=white) ![Google Earth Engine](https://img.shields.io/badge/Google%20Earth%20Engine-geospatial-176B46?logo=googleearth&logoColor=white) ![Sentinel-2](https://img.shields.io/badge/Sentinel--2-L2A-176B46) ![XGBoost](https://img.shields.io/badge/XGBoost-3.2-334155) ![FastAPI](https://img.shields.io/badge/FastAPI-API-176B46?logo=fastapi&logoColor=white) ![React](https://img.shields.io/badge/React-18-334155?logo=react&logoColor=white) ![Leaflet](https://img.shields.io/badge/Leaflet-maps-176B46?logo=leaflet&logoColor=white) ![Docker](https://img.shields.io/badge/Docker-container-334155?logo=docker&logoColor=white) [![Demo checks](https://github.com/oloobrian/mau-carbon-watch/actions/workflows/ci.yml/badge.svg)](https://github.com/oloobrian/mau-carbon-watch/actions/workflows/ci.yml)

## Research background and acknowledgments

The project grew out of technical assistance provided to **Onyango Fred Junior**, whose MSc Applied Statistics research at Jomo Kenyatta University of Agriculture and Technology (JKUAT) is titled *Leveraging Machine Learning and Satellite Remote Sensing to Estimate Carbon Sequestration in the Mau Forest Complex*.

**Brian Ochieng Oloo**, BSc Mathematics and Computer Science (JKUAT), contributed as a **Research Software Engineering Contributor and Technical Research Assistant**. The collaboration supported Google Earth Engine workflows, geospatial sampling, preparation of field-linked data, extraction of satellite features and integration of supplied machine learning model interfaces into the monitoring software. The academic research and thesis authorship belong to Onyango Fred Junior. Brian reports being acknowledged in the thesis as Brian Oloo, and the researcher has confirmed permission for public attribution.

Thank you to Onyango for the research collaboration and to the open-source and satellite-data communities supporting the implementation.

See the [academic background](docs/research-background.md) and [contributions and attribution](docs/contributions-and-attribution.md) for evidence and the respective research and software roles.

## Research-to-deployment workflow

Historical work explored eight forest boundary assets, field-coordinate and date matching, Sentinel-2 extraction over 2020–2024, 10 m sampling, buffers, neighboring pixels and additional environmental predictors. The application follows the original prototype brief's six selectable regions (Eastern Mau, Southern Mau, Western Mau, Maasai Mau, South West Mau and Transmara), plus the whole complex. The [historical research timeline and architecture](docs/research-history.md) reconciles the available boundary evidence and documents the recovered workflows, technical challenges and unresolved methodological details.

The maintained live workflow derives seven Sentinel-2 vegetation indices and scores both periods with a supplied XGBoost model on paired usable pixels. The numeric outputs are modeled carbon density comparisons in tonnes of carbon per hectare. A separately fitted Random Forest surrogate provides an approximate spatial change overlay.

The public synthetic demo runs locally in the visitor's browser on GitHub Pages, using the same deterministic comparison recipe and illustrative warning thresholds as the FastAPI demo. It supports region and period selection, dashboards, interactive basemaps and PDF/Excel downloads. The image below is a screenshot of the running synthetic demo.

![Actual dashboard from the synthetic demo](assets/synthetic-dashboard.png)

## What the app supports

- Area selection, inclusive date ranges, monitoring status, and results.
- Density comparisons, relative change, warning levels, and Excel and PDF reports.
- Leaflet basemaps and an approximate Random Forest change overlay when an authorized live run can produce it.
- Token-gated threshold configuration.

```mermaid
flowchart LR
  R["Region and two periods"] --> P["Public browser-only synthetic comparison"]
  P --> O["Dashboard and reports"]
  R --> J["FastAPI monitoring job"]
  J --> D["API-backed synthetic comparison"]
  J --> S["Authorized Sentinel-2 workflow"]
  S --> X["XGBoost on paired usable pixels"]
  X --> M["Approximate Random Forest overlay"]
  D --> O
  X --> O
```

See the [monitoring methodology](docs/monitoring.md), [feature contract](docs/feature-contract.md) and [scientific validation findings](docs/scientific-validation.md) for formulas, spatial coverage and comparison safeguards. The [research reproducibility framework](research/README.md) provides sanitized examples and validation procedures.

## Run the demo locally

The hosted demo requires no installation or credentials. For the API-backed local demo, use Python 3.11 and Node.js 22. Start the API in a PowerShell terminal from the repository root:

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
| `docs/`, `data/` | Research history, academic attribution, scientific methodology, software documentation, and a synthetic data schema |
| `assets/` | Project banner and actual synthetic-dashboard screenshot |
| `research/` | Illustrative Earth Engine workflow, model contract checker and evaluation template |

### Tests

Run `python -m pip install -r requirements-dev.txt` and `python -m pytest -q` from `backend/`. Run `corepack pnpm build` from `frontend/`.

## Scientific interpretation and project status

The software supports exploratory monitoring. Confirm comparison quality and corroborate potential declines through field verification before operational decisions. Differences between remotely modeled densities carry uncertainty and require independent validation before interpretation as carbon stock changes or sequestration rates. The default warning thresholds are illustrative and configurable.

The [scientific methodology and data provenance](docs/scientific-methodology.md) explain the biomass and carbon conversion assumptions, units, the distinction between measured plots, generated observations, historical modeled carbon references, predictors and model outputs, and limits of the current scientific evidence. The [feature contract](docs/feature-contract.md) records the deployed formulas and an unresolved historical red-edge discrepancy.

The public software and synthetic demonstration are implemented. Authorized live monitoring requires validated geometry coverage, the approved model and matching preprocessing. Further scientific development is tracked in the [research and deployment roadmap](docs/roadmap.md).

## Academic attribution and intellectual property

The [MIT license](LICENSE) covers the released software. The underlying MSc research, unpublished measurements, trained model artifacts and third-party source data have separate ownership and usage terms. The researcher has authorized public acknowledgment of the collaboration. Release and use of restricted research materials require separately established rights.

Cite the repository and its exact revision when referencing the software. Formal academic citation details and final methodology require review with the thesis author. See the [attribution and intellectual property record](docs/contributions-and-attribution.md).
