# Model evaluation record

Complete with the academic researcher using authorized inputs. Empty cells indicate evidence to recover. Record model performance only from documented held-out evaluation.

| Item | Evidence or configuration |
| --- | --- |
| Dataset version and private checksum | |
| Source observation type and independent grouping key | |
| Field measurement protocol and plot area | |
| Biomass target definition, units and area conversion | |
| Imagery collection, dates, mask, composite and grid | |
| Feature order, formulas (including RENDVI), scaling and missing-data handling | |
| Model artifact version and SHA-256 | |
| Train/validation/test grouping, time windows and random seed | |
| Sample counts by independent unit and split | |
| Held-out MAE and RMSE in stated target units | |
| Held-out R² and bias | |
| Spatial and temporal generalization findings | |
| Prediction intervals, calibration and limitations | |
| XGBoost to Random Forest surrogate agreement | |
| Approved boundary edition and spatial coverage | |
| Researcher review and authorization | |

Preserve repeated plot dates and spatial neighborhoods within grouped splits. Check for leakage through shared reference-raster cells. Report sample coverage, missingness and uncertainty alongside performance. Compare all predictions against an independently defined target and validated spatial support before interpreting carbon density changes.
