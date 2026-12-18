# Biomass, carbon and scientific interpretation

This document distinguishes the verified application conversion and historical research artifacts from the final academic methodology, which requires confirmation against the MSc thesis and approved training records.

## Biomass and carbon conversions

The recovered deployment metadata describes a per-pixel above-ground biomass regression target, nominal 10 m pixel area, root-to-shoot ratio of 0.24 and carbon fraction of 0.47. Its legacy target-unit label was inconsistent with the scoring wrapper, which returns AGB mass in tonnes for an input observation. The corrected application contract specifies tonnes of biomass per modeled pixel. Confirmation that the original trained response corresponds to this pixel area requires primary research evidence. The carbon fraction also occurs in historical methods sidecars. These are the assumptions used in the deployment configuration. Their final academic adoption, ecological applicability and validation remain unverified.

| Quantity | Calculation under the deployment assumptions | Unit |
| --- | --- | --- |
| Above-ground biomass (AGB) | XGBoost regression output for one modeled pixel | t biomass per pixel |
| Below-ground biomass (BGB) | AGB × 0.24 | t biomass per pixel |
| Total biomass | AGB + BGB | t biomass per pixel |
| Pixel carbon stock | Total biomass × 0.47 | t C per pixel |
| Pixel carbon density | Pixel carbon stock / 0.01 ha | t C/ha |
| Region comparison statistic | Mean density across paired usable pixels | t C/ha |
| Modeled carbon density change | Current mean − previous mean | t C/ha |
| Relative change | 100 × density change / previous mean | % |
| Carbon dioxide equivalent of a carbon mass | Carbon mass × 44/12 | t CO₂e |

The 0.01 ha area is derived from a nominal 10 m × 10 m pixel. Several Sentinel-2 bands have native 20 m resolution. Area and spatial support must be validated for any approved study geometry. CO₂e describes a mass conversion on a stated spatial and temporal basis. The application reports mean modeled density and relative change. Whole-area stock totals, annual sequestration rates and CO₂e accounting require additional methods.

The paired-pixel design compares both periods using the same valid locations. This reduces variation from different compared locations while leaving uncertainty from seasonal variation, cloud-associated missingness, field measurements, model performance, extrapolation and spatial autocorrelation. A short-period difference in remotely predicted carbon density is a screening indicator. It cannot establish a verified sequestration rate, removals, emissions or a specific disturbance cause.

## Data provenance

| Observation class | Origin and interpretation |
| --- | --- |
| Field-derived observations | Measured plot attributes and field-linked biomass estimates. Biomass values may already incorporate allometric estimation. Confirm units, plot area, field protocol and dates with the researcher. |
| Generated samples | Coordinates selected by a forest mask and raster sampling, including neighboring pixels. These records carry no independent field measurement by virtue of their location. |
| Historical modeled reference values | WCMC biomass carbon-density estimates for 2010, combining above- and below-ground modeled carbon pools. The original product has an approximately 300 m spatial scale. Repeated linkage to annual imagery from 2020–2024 yields historical reference labels, not contemporary measured annual stock. |
| Satellite-derived predictors | Sentinel-2 spectral reflectance and index features, with separate exploratory vegetation, height and texture work. Preserve source products, acquisition dates, cloud masks, quality flags and native resolution. |
| Machine learning predictions | Fitted-model biomass estimates, derived carbon densities and approximate Random Forest visualization. Predictions inherit training and input uncertainties. |
| Synthetic demonstration values | Deterministic example data used to exercise the public application, dashboard, warnings and exports. |

Resampling the WCMC historical reference to 10 m changes the grid representation while retaining the coarse underlying reference support. Correlated pixels or repeated reference values can substantially inflate apparent sample independence. [WCMC biomass carbon density catalog](https://developers.google.com/earth-engine/datasets/catalog/WCMC_biomass_carbon_density_v1_0).

## Model interface and reproducibility

The recovered model bundle documents an R Random Forest model and an XGBoost JSON booster. The deployed numerical inference uses XGBoost with the ordered features NDVI, EVI, SAVI, NDMI, NBR, CIre and RENDVI. The map is an Earth Engine Random Forest surrogate fitted to XGBoost outputs. It requires independent agreement checks before scientific interpretation of spatial patterns.

The [feature contract](feature-contract.md) records the exact deployed expressions, units, order and preprocessing, including a historical red-edge discrepancy. The application requires verified training parity before live inference. The original training run, target derivation, data splits, model selection, metric values and uncertainty estimates were unavailable for verification. No performance claims are made.

A reproducible scientific validation study should group related rows by their measured plot or independent source unit, keep repeated dates and neighboring pixels together across splits, avoid leakage from resampled coarse reference values, evaluate spatial and temporal generalization, and document held-out MAE, RMSE, R², bias and calibrated uncertainty with units and sample support. These are validation requirements for future work.

## Scientific safeguards and warnings

See the [monitoring methodology](monitoring.md) for threshold values, paired support, missing-data handling, date validation and reporting. Green, yellow, orange and red warnings are configurable operational screening levels. Their scientific calibration requires research validation. A potential decline warrants imagery review and field verification.

The prototype supports research-oriented exploration. A certified carbon accounting, carbon credit verification or regulatory monitoring, reporting and verification workflow would require independently approved data, methods, validation and governance.
