# Development and deployment

The [README](../README.md) starts the default synthetic demo. Local development uses Python 3.11 and Node.js 22. The frontend uses the frozen pnpm lockfile; the backend requirements pin tested direct dependencies. Python transitive dependency resolution still occurs at install time.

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

## Single-service container

```sh
docker build -t mau-carbon-watch .
docker run --rm -p 127.0.0.1:7860:7860 mau-carbon-watch
```

The container serves the app and API on port 7860. It includes the Pango and Cairo libraries needed by WeasyPrint. On machines without compatible native libraries, the PDF endpoint reports unavailability and Excel remains available.

Mount approved geometry and model files read-only for live operation. Configure a separate writable config volume for persistent threshold edits. Keep the single Uvicorn worker until a shared queue and storage are configured. For a multi-user live service, add authentication, operator quotas, a durable job worker, and monitoring for Earth Engine usage. A browser timeout ends waiting in that browser; server-side job cancellation is a separate concern.

## Verification

Run `python -m pytest -q` in `backend/` after installing `requirements-dev.txt`, and `corepack pnpm build` in `frontend/`. The CI workflow uses offline or mocked research inputs. For an authorized live acceptance run, document exact artifact and boundary versions, dates, scene counts, paired sample counts, calculation parity, and surrogate residuals. Keep credentials and case-level outputs private.
