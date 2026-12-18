# Research-to-deployment roadmap

The following status reflects the inspected artifacts, existing source and public synthetic/mocked verification. Live scientific validation requires authorized research inputs.

| Capability | Status | Evidence or remaining work |
| --- | --- | --- |
| Coordinate parsing, station aggregation, plot attribution, field-date imagery matching | Historical research experiment | Recovered scripts and tables. Final dataset and date/CRS reconciliation are pending. |
| Sentinel-2 extraction, generated sampling, exact pixels, buffers and neighborhoods | Historical research experiment | Export schemas and technical counts recovered. Reproduce with approved versions, masks and coordinates. |
| GEDI, LAI, EVI and GLCM exploration | Historical research experiment / partly verified | Some products and exports recovered; exact product and texture recipes require original scripts. |
| Public browser-only synthetic demonstration | Implemented and verified over HTTPS | GitHub Pages, desktop/mobile comparison, interactive basemaps and PDF/Excel downloads. |
| Six region selections and whole-complex interface | Implemented and verified in demo | Local audit found invalid whole-complex topology; approved repair and OlPusimoru asset reconciliation remain necessary. |
| Monthly comparison UI, warnings, job status, PDF and Excel reports | Implemented and verified in offline checks | Synthetic inputs and mocked dependencies establish software behavior. Native PDF dependencies are needed for real export. |
| Live Sentinel-2 composite and paired-feature extraction | Implemented, live validation pending | Guarded Earth Engine path, quality checks and common support. Execute an authorized acceptance run. |
| XGBoost loading and inference | Implemented, live validation pending | Explicit feature-order and training-parity gate. Resolve historical RENDVI discrepancy and target units. |
| Approximate Random Forest change overlay | Implemented, live validation pending | Surrogate requires residual and spatial-quality validation. |
| Threshold configuration | Implemented and verified in offline checks | Token-gated illustrative thresholds; scientific calibration pending. |
| Model and boundary upload/management UI; independent model choice | Planned | The prototype brief proposed administration and multiple model choices. Current live configuration supplies approved files externally. |
| Reproducible training, validated stock estimates and uncertainty | Blocked by research data and authorization requirements | Confirm final academic methodology, observation lineage, approved artifacts and evaluation design. |

## Next milestones

1. **Research evidence and attribution.** Review the final thesis with the researcher, reconcile source copies, complete the private provenance manifest and agree approved scholarly attribution and licenses.
2. **Field and spatial harmonization.** Validate plot identifiers, dates, coordinates and CRS. Audit overlap and coverage of the eight historical assets relative to the six application regions and whole-complex geometry. Reproduce historical extraction with approved sources.
3. **Model reproducibility.** Recover the authoritative feature and target contract, resolve the red-edge formula, document training versions and run spatially grouped and temporal validation. Quantify model applicability and uncertainty before live operational use.
4. **Monitoring quality.** Evaluate seasonal comparability, image availability and valid coverage, and validate surrogate residuals. Calibrate warning thresholds against independent evidence and define repeatable field-verification procedures.
5. **Deployment readiness.** Perform controlled live acceptance tests using authorized files and credentials. Review shared job processing, quotas, authentication, auditability and reproducible reporting as needed for a multi-user service.
6. **Scientific review.** Agree with the MSc researcher how model outputs relate to the study's scope, validation and limitations before communicating whole-area biomass, carbon stock or sequestration estimates as scientific results.

See [historical workflows](research-history.md), [scientific methodology](scientific-methodology.md) and [deployment](deployment.md) for the supporting context.
