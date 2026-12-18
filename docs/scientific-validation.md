# Scientific validation findings

This release reviewed the private model bundle, deployment metadata, field and satellite extraction evidence, and local application boundary copies. The academic research remains attributed to Onyango Fred Junior, with technical research assistance and software engineering contributed by Brian Ochieng Oloo.

## Model and feature evidence

| Item | Verified evidence | Scientific status |
| --- | --- | --- |
| Fitted XGBoost feature order | Bundle metadata, scoring wrapper and booster header agree on NDVI, EVI, SAVI, NDMI, NBR, CIre, RENDVI. The private application copy is byte-identical to the bundle booster. Its version 3.3.0 header loads with the pinned XGBoost 3.2.0 library. | Interface verified. |
| Historical red-edge formula | Earlier exact-pixel extraction values match (B8 − B5) / (B8 + B5); the application's expression is (B7 − B6) / (B7 + B6). | Actual training formula unresolved. A fitted tree's feature names and thresholds cannot identify a transform. |
| Training provenance | The bundle describes a merged complete-case dataset, a split and tuned Random Forest/XGBoost artifacts. Metadata contains reported evaluation metrics and links the preprocessing to a thesis R Markdown. | The referenced training dataset and R Markdown were unavailable; the split, preprocessing and metrics could not be independently reproduced. Unpublished metric values remain private. |
| Target | Bundle metadata names the response `AGB_t`; both scoring wrappers convert AGB mass in tonnes to carbon mass in tonnes. | Input observation area and allometric methodology remain to be established. |
| Density conversion | Legacy deployment metadata had a per-pixel comment but incorrectly declared the target unit as `t C/ha`. The software divides carbon mass by the nominal 0.01 ha pixel area. | Corrected the required contract unit to `t biomass/pixel`. The scientific applicability of 0.01 ha to the trained response remains unverified. |
| Preprocessing | Maintained Earth Engine code applies SCL masking, scaled reflectance, median composites and seven ordered formulas. The prediction wrapper selects columns by name. | Training feature extraction, missingness and spatial/temporal grouping require the original workflow. |
| Artifact identity | The live loader now requires an exact SHA-256 checksum in addition to the declared feature contract, verified flag and ordered booster feature names. | Structural validation can be reproduced, while scientific approval requires primary training evidence. |

No changes to the deployed RENDVI expression were made. The illustrative contract deliberately leaves training parity unverified and carries a placeholder checksum. An older contract declaring carbon density as a biomass output fails validation. For one tonne of above-ground biomass per nominal 0.01 ha pixel, the existing assumptions imply 1.24 t total biomass, 0.5828 t C and 58.28 t C/ha. These are conversion checks, with no inference on academic data.

## Boundary audit

A local geometry audit used Shapely topology checks and projected area comparisons in EPSG:6933, a global equal-area CRS. The private source geometry files were inspected in place. The six application region geometries are individually valid. The supplied whole-complex multipolygon has invalid overlapping component topology; its individual polygon parts were valid. A diagnostic in-memory dissolve produced a valid union. Small overlaps were observed between Transmara and two other regions.

The diagnostic union contains the six application regions plus additional Mau Narok coverage consistent with the recovered source geometry. Reviewed WDPA source files give matching geometries for Eastern Mau, Southern Mau, Western Mau, Maasai Mau and South West Mau, and a separate Mau Narok geometry. The Transmara application copy is present, but its original Earth Engine asset geometry was unavailable for an independent equivalence check. The original OlPusimoru asset geometry was also unavailable. Consequently whole-complex completeness against all eight historical assets is still unresolved.

The runtime now rejects invalid polygon topology. The diagnostic dissolve was for comparison only and requires researcher review before a replacement live boundary can be approved. Exact local source areas and overlap calculations remain in the private audit record, alongside the original licensed inputs.

## Acceptance conditions for live scientific inference

- Recover the training script and authorized training dataset lineage, including explicit RENDVI definition and target derivation.
- Establish the original field or generated observation support and biomass units, then confirm the modeled pixel-area conversion or revise the approved methodology.
- Obtain and approve the exact model and complete boundary release.
- Review spatial and temporal grouping, held-out performance, uncertainty, source coverage and surrogate agreement with the academic researcher.
- Retain the existing parity gate and reject missing, incompatible or invalid artifacts.

Use the [model contract checker and reproducibility framework](../research/README.md) and [evaluation record](../research/model-evaluation-template.md) for authorized validation. The public synthetic demonstration operates independently of fitted artifacts.
