# Development and deployment

The [README](../README.md) starts the default synthetic demo. Local development uses Python 3.11 and Node.js 22. The frontend uses the frozen pnpm lockfile. The backend pins direct requirements and [security constraints](../backend/constraints.txt) for audited transitive dependencies. Python transitive dependency resolution still occurs at install time; CI audits the resolved environment.

## Configuration

Copy `.env.example` to `backend/.env` from the repository root, or supply environment variables from the backend working directory. Prefer deployment secrets and mounts for live credentials and files.

| Variable | Use |
| --- | --- |
| `DEMO_MODE` | Defaults to `true`. A live configuration error returns a failure instead of a demonstration result. |
| `GEE_PROJECT`, `GEE_SERVICE_ACCOUNT` | Authorized Earth Engine project and account |
| `GEE_KEY_FILE`, `GEE_KEY_JSON` | Protected key path or injected inline secret. Inline secret takes precedence. |
| `GEE_TIMEOUT_SECONDS` | Earth Engine client request deadline, default 90 seconds |
| `MODEL_META_PATH`, `MODEL_PATH` | Privately supplied contract and optional explicit JSON model location |
| `BOUNDARIES_DIR` | Approved WGS84 GeoJSON directory |
| `MINIMUM_PAIRED_PIXELS` | Live comparison floor, default 100 |
| `MAX_ACTIVE_JOBS`, `JOB_RETENTION_SECONDS` | Single-worker job controls, defaults two active jobs and one hour of result retention |
| `ADMIN_TOKEN`, `THRESHOLDS_PATH` | Optional editing credential and JSON config location. Use TLS for edits in hosted environments. |
| `CORS_ORIGINS` | Comma-separated allowed frontend origins. The Docker frontend and API normally share an origin. |

The [model contract example](../backend/config/model_contract.example.json) is an instructional template. It deliberately leaves parity unverified. Verify every feature transform against the training workflow and use a versioned, approved artifact and matching contract before enabling live inference.

## Public synthetic deployment

The [public synthetic demonstration](https://oloobrian.github.io/mau-carbon-watch/) is deployed through GitHub Pages. The build uses the existing React interface and a browser-only synthetic comparison adapter. It shares the backend's deterministic density recipe and warning configuration, and its regression fixtures cover the six blocks and entire-complex option. The app uses hash-based navigation, validates inputs, retains only the latest comparison in the current tab, and generates downloadable PDF and XLSX reports locally. Its map offers interactive basemaps; scientific change overlays require authorized live inference. Public administration is read-only, and credentials and fitted models are absent from the static artifact.

Build locally with:

```sh
cd frontend
corepack pnpm install --frozen-lockfile
corepack pnpm test
corepack pnpm build:pages
corepack pnpm preview
```

The [Pages workflow](../.github/workflows/pages.yml) tests the backend contracts and browser demo, builds and uploads only the static frontend artifact, then deploys through GitHub Actions. HTTPS is provided by GitHub Pages. Site availability is checked automatically with an HTTPS request after deployment. Browser acceptance tests exercise synthetic health, monitoring, desktop and mobile layouts, maps and report downloads. There is no server-side monitoring job or authentication service in the public deployment.

| Hosting approach | Assessment |
| --- | --- |
| GitHub Pages | Selected. Public portfolio site, no paid plan or backend compute needed. Estimated monthly hosting cost USD 0 within published quotas. |
| Vercel or Cloudflare Pages | Static frontend alternatives; another hosting account is unnecessary for the selected architecture. |
| Render free web service | Can run the existing Docker/FastAPI app but idles after inactivity, has limited compute and requires separately configured hosting. |
| Hugging Face Docker Spaces | The existing research deployment is private. New free CPU compute Spaces may require an eligible subscription. |

The Pages site is subject to [GitHub Pages limits](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits), including a soft 100 GB monthly bandwidth limit and service rate limits. Monitoring computation and report generation run in the browser, with one current result and no public server-side job queue. Interactive basemaps are served by third-party tile providers and their terms apply. [Render free hosting limitations](https://render.com/docs/free) and [Hugging Face Spaces hardware rules](https://huggingface.co/docs/hub/spaces-overview) inform the hosting selection.

## Single-service container

```sh
docker build -t mau-carbon-watch .
docker run --rm -p 127.0.0.1:7860:7860 mau-carbon-watch
```

The container serves the app and API on port 7860. It includes the Pango and Cairo libraries needed by WeasyPrint. On machines without compatible native libraries, the PDF endpoint reports unavailability and Excel remains available.

Mount approved geometry and model files read-only for live operation. Configure a separate writable config volume for persistent threshold edits. Keep the single Uvicorn worker until a shared queue and storage are configured. For a multi-user live service, add authentication, operator quotas, a durable job worker, and monitoring for Earth Engine usage. A browser timeout ends waiting in that browser; server-side job cancellation is a separate concern.

## Verification

Run `python -m pytest -q` in `backend/` after installing `requirements-dev.txt`, and `corepack pnpm build` in `frontend/`. The CI workflow uses offline or mocked research inputs. For an authorized live acceptance run, document exact artifact and boundary versions, dates, scene counts, paired sample counts, calculation parity, and surrogate residuals. Keep credentials and case-level outputs private.
