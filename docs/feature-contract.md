# Sentinel-2 feature and model contract

The lookup order is case-sensitive and checked against the XGBoost artifact at load time. The input matrix contains seven finite floating-point, dimensionless reflectance-derived values per pixel. Earth Engine geospatial inputs are projected onto one common working grid for paired sampling.

| Position | Name | Implemented expression on scaled reflectance | Native band support | Intended interpretation |
| --- | --- | --- | --- | --- |
| 1 | `NDVI` | `(B8 - B4) / (B8 + B4)` | 10 m | Canopy greenness |
| 2 | `EVI` | `2.5 * (B8 - B4) / (B8 + 6*B4 - 7.5*B2 + 1)` | 10 m | Greenness with atmospheric and background adjustment terms |
| 3 | `SAVI` | `1.5 * (B8 - B4) / (B8 + B4 + 0.5)` | 10 m | Sensitivity to soil background |
| 4 | `NDMI` | `(B8 - B11) / (B8 + B11)` | 10 m / 20 m | Moisture-sensitive reflectance contrast |
| 5 | `NBR` | `(B8 - B12) / (B8 + B12)` | 10 m / 20 m | SWIR contrast sensitive to vegetation and disturbance |
| 6 | `CIre` | `B8 / B5 - 1` | 10 m / 20 m | Red-edge chlorophyll proxy |
| 7 | `RENDVI` | `(B7 - B6) / (B7 + B6)` in the application | 20 m | Red-edge contrast. |

B2 is blue, B4 red, B5/B6/B7 red edge, B8 broad near infrared, and B11/B12 short-wave infrared. B3 and B8A exist in the source collection. The seven feature expressions above have no dependence on those two bands. Earth Engine `normalizedDifference` masks negative input values. The workflow applies a scene-cloud limit and SCL masking before the bandwise median, divides scaled reflectance by 10,000, and computes features after the composite. It applies no learned feature scaler. Masked, missing, or non-finite values remove the pair. The working grid does not upgrade a source band's native resolution. [Sentinel-2 band specifications](https://developers.google.com/earth-engine/datasets/catalog/COPERNICUS_S2_SR_HARMONIZED) and [Earth Engine normalized difference semantics](https://developers.google.com/earth-engine/apidocs/ee-image-normalizeddifference).

## Historical red-edge discrepancy

A formula audit of 377 records in an earlier exact-pixel seasonal export found that its `CIre` values matched `B8 / B5 - 1` in all inspected records (absolute tolerance 1e-6). The exported `RENDVI` values instead matched `(B8 - B5) / (B8 + B5)` across those records. The application's `(B7 - B6) / (B7 + B6)` expression matched none. An earlier recovered script called the former expression NDRE.

This evidence establishes an inconsistency between the historical export and the maintained feature expression. The original training transformations used by the supplied booster remain unverified. Retain the training-parity requirement and resolve the formula against the approved model training records before enabling live inference. Raw spectral bands, scene counts, GEDI and other exploratory variables are outside the seven-feature model input. See the [historical workflows](research-history.md).

## Live model requirements

The loader requires explicit confirmation of training parity, the exact artifact SHA-256 checksum and ordered feature names from the JSON booster. The declared `AGB_t` response must be biomass per modeled pixel (`t biomass/pixel`), with 0.01 ha explicitly validated as its support. Legacy metadata declaring `t C/ha` fails the contract; that is the density output after conversion. Validate preprocessing, area and units against the original training workflow. See the [scientific validation findings](scientific-validation.md). The [example contract](../backend/config/model_contract.example.json) keeps parity unverified and is suitable for illustrating the schema.
