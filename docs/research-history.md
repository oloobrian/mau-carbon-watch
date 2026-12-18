# Historical Earth Engine research and application development

The collaboration spans 2025–2026 according to the project background. The dated materials recovered during the engineering review establish a boundary source edition from 2025 and specific technical artifacts from 2026. Satellite observations associated with the research exports cover 2020–2024. These are distinct timelines.

## Evidence and chronology

| Period | Evidence recovered | Scope of verification |
| --- | --- | --- |
| August 2025 | Protected-area boundary source edition | Identifiable source edition. The date of first workflow execution remains unverified. |
| April 2026 | Field-data tables, exact-pixel seasonal CSVs, neighborhood and plot-debug exports, station-processing script | Inspected local copies, headers, row counts, formula consistency, missing values and file identity. |
| July 2026 | Eight-boundary Earth Engine extraction script, model bundle documentation and wrappers, five-page prototype brief | Inspected scripting and model interface. The brief establishes the application requirements. Local Git history records development of the API, dashboard, model integration and surrogate map. |
| December 2026 | Public source release and engineering hardening | Source-only application, synthetic demo, guarded live configuration, paired-pixel inference, warning and reporting safeguards, and automated checks. |

File modification dates are evidence of the available copies. The exact creation dates, individual authorship of every recovered script and complete execution history require the original research records. The full MSc thesis, original training notebook and final model evaluation report were unavailable for independent review.

The original brief and historical artifacts remain in authorized local storage. This document summarizes their technical evidence without reproducing restricted files.

## Geographical scope

The earlier Earth Engine extraction script merged eight named forest-boundary asset collections and associated reconstructed points with the first intersecting feature. Points without an intersection received an outside-area label.

| Historical asset label | Application selection |
| --- | --- |
| MauNarok | No separate selector; local boundary notes describe Mau Narok as part of the whole-complex union |
| EasternMau | Eastern Mau |
| SouthernMau | Southern Mau |
| WesternMau | Western Mau |
| MaasaiMau | Maasai Mau |
| SouthWestMau | South West Mau |
| Transmara | Transmara |
| OlPusimoru | No separate selector; inclusion in the whole-complex geometry remains unverified |

The brief specified six separately selectable blocks plus the entire Mau Forest Complex. The application follows that interface. Earlier assets may overlap or have different source editions and geometry coverage. A first-intersection label is an attribution rule, and cannot establish mutually exclusive regions or complete area coverage. Confirm dissolution, overlaps, boundaries, inclusion of Mau Narok and Ol Pusimoru, and area calculations before producing whole-complex stock totals. Historical protected-area geometries require separate permission under the [Protected Planet terms](https://www.protectedplanet.net/en/legal).

## Field preparation and plot identity

Recovered station code parses coordinates, groups station records and aggregates locations, creates station identifiers, and exports CSV and GeoJSON. The field-date extraction script reconstructs WGS84 point geometries from longitude and latitude, checks forest intersections and accepts ISO and day/month/year dates. Labels resembling eastings and northings require a coordinate reference system check before interpretation. Grouping a station's coordinates may change the location used for sampling, so source plot identity and measured-location accuracy need to be retained.

The following counts describe inspected file structures rather than research outcomes. Alternate filenames may refer to identical copies. The counts do not establish the final MSc analysis population.

| Artifact | Local inspection |
| --- | --- |
| `Mau_Complex_Extracted_Data.csv` | 1,022 data rows, 40 columns, 83 distinct nonblank values in the detected plot-ID field. |
| `Mau_Region_Data.csv` and `Mau_Region_Data_v2.csv` | Byte-identical CSV copies, each with 693 data rows, 40 columns and 53 distinct nonblank plot identifiers. |
| Exact-pixel seasonal extraction | 377 records, 23 distinct nonblank measured-plot labels and complete values for the seven named index columns. A separate final-named variant has the same row count and different content. |
| Neighborhood exports | 3 × 3 expansion, 3,393 rows. Two 5 × 5 variants, 9,425 rows each with different content. Forest-masked 3 × 3 export, zero data rows. |
| Plot debug output | 23 rows, including five complete feature rows and 18 with invalid or missing field dates and blank values for all seven indices. |
| Generated forest-point export | 4,345 distinct generated identifiers. The stated target was 5,000. |
| WCMC-linked annual table | 1,885 rows, with 377 export-level identifiers repeated over five years. |

Confirm filtering, coordinate validity, duplicate handling, differences between workbook and CSV layouts, and the relationship between station, plot and export identifiers. A field measurement, a generated point, repeated annual sampling and neighboring pixels have distinct observation identities.

## Sentinel-2 extraction and temporal alignment

The recovered field-date script uses Sentinel-2 Level-2A surface reflectance, a scene cloud threshold below 70%, and exclusion of SCL classes 3, 8, 9, 10 and 11 (cloud shadow, cloud, cirrus and snow/ice). It uses a window of 30 days either side of the field date, widens the window by 60 days at both ends when no images are found, records scene availability, creates a median composite, and scales reflectance by 10,000. Extraction uses a 15 m local buffer and a nominal 10 m reduction scale. Separate research export names and schemas establish March–June seasonal sampling during 2020–2024 and date-matching experiments.

The maintained application derives its own features from monthly or shorter selected-period composites using a scene limit below 60%, SCL masking and common spatial support. See the [feature contract](feature-contract.md) and [monitoring workflow](monitoring.md). Historical QA60 masking and a final annual-composite recipe were reported but could not be verified against complete original scripts. Scene filters, pixel masks and date selection are relevant to usable coverage and seasonal comparability. [Sentinel-2 product specifications](https://developers.google.com/earth-engine/datasets/catalog/COPERNICUS_S2_SR_HARMONIZED).

## Spatial sampling and environmental features

The reviewed materials show:

- Exact-location and exact-pixel sampling on a nominal 10 m Sentinel-2 working grid.
- Circular 10 m and 20 m buffer summary exports, alongside the separate 15 m field-date script.
- Explicit 3 × 3 and 5 × 5 pixel neighborhood expansions, which preserve spatial relationships between records.
- A WorldCover v200 tree-cover mask (class 10) in a station-processing helper. The 2021 reference land-cover product is static with respect to the full 2020–2024 study period.
- Earth Engine collection availability checks, scene counts, date parsing and missing-feature diagnostics.
- EVI, LAI, GEDI above-ground biomass density and canopy-height exploration evidenced by local artifacts.

The initial approximately 500-point experiment was reported in the research background. Its original export and execution record were unavailable. The intended 5,000-point sampling target and observed export count must be reconciled against masking, projection and sample-generation settings. The exact MODIS products for EVI and LAI and use of GEDI RH98 remain unconfirmed. GLCM contrast and entropy were reported as exploratory predictors, but the texture source band, integer quantization, neighborhood parameters and original implementation could not be independently established. These features are outside the deployed seven-column model interface. [WorldCover v200](https://developers.google.com/earth-engine/datasets/catalog/ESA_WorldCover_v200) · [GEDI L2A relative height product](https://developers.google.com/earth-engine/datasets/catalog/LARSE_GEDI_GEDI02_A_002_MONTHLY).

The empty forest-masked export and missing date rows are observed technical limitations. The available evidence does not establish successful resolution of reported memory-limit errors, incorrect GLCM band names or failed texture calculations. Reproducible extraction requires retaining image timestamps, masks, projections, scale, plot identifiers and observation-level quality flags.

## From research workflows to deployment

```mermaid
flowchart TD
  subgraph Research["MSc research and technical assistance"]
    F["Field records and plot preparation"] --> P["Date and spatial alignment"]
    B["Historical forest boundary assets"] --> P
    S["Sentinel-2 imagery and masking"] --> E["Composites and feature extraction"]
    P --> E
    E --> T["Research exports and feature experiments"]
    G["Generated sample locations"] --> E
    W["Historical modeled carbon reference"] --> T
  end
  T -.-> C["Research context and model interface"]
  M["Supplied Random Forest and XGBoost bundle"] --> C
  Q["Original monitoring prototype brief"] --> A
  C --> A["Mau Carbon Watch API and application"]
  A --> I["Authorized paired-pixel XGBoost inference"]
  A --> D["Public synthetic demo"]
  I --> R["Density comparisons and warnings"]
  I --> L["Approximate Random Forest map overlay"]
  D --> R
  R --> O["React dashboard and PDF / Excel reports"]
  L --> O
```

The dashed link describes historical context. The available evidence does not establish which specific exports trained the supplied model. The private bundle contains documentation for an R Random Forest and an XGBoost JSON booster, and prediction wrappers with seven ordered inputs. In July 2026 the application integrated XGBoost and developed an approximate map workflow, moving from an early NDVI proxy to a Random Forest surrogate fitted to XGBoost predictions. The surrogate remains distinct from the numeric XGBoost inference.

See the [technical contribution record](contributions-and-attribution.md), [scientific methodology](scientific-methodology.md) and [roadmap](roadmap.md).
