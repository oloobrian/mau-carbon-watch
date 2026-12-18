# Monitoring and interpretation

The synthetic demo exercises the app without imagery, geometry files, or a fitted model. Authorized live mode loads one boundary and compares two inclusive ranges of up to 31 days. The ranges must be ordered and disjoint.

The live implementation builds masked Sentinel-2 Level-2A median composites, calculates the [seven configured features](feature-contract.md), and scores both periods on a common set of valid pixel locations. Scene counts and paired pixel counts describe the available support. The default minimum of 100 pairs is an engineering safeguard. It does not establish representative coverage.

The live contract requires the XGBoost output to represent above-ground biomass in tonnes per modeled pixel, with the target units and area independently verified before live scoring. Given an approved root-to-shoot factor and carbon fraction, estimated pixel carbon is `AGB * (1 + root_shoot) * carbon_fraction`. Dividing by pixel area in hectares gives t C/ha. The reported density for each period is the mean across paired usable pixels. Relative change is `100 * (current - previous) / previous`. A near-zero baseline, negative predictions, and non-finite predictions prevent classification.

The map uses an Earth Engine Random Forest surrogate fitted to XGBoost predictions. It is an approximate layer distinct from the numeric comparison. The public synthetic demo shows the basemap.

| Default warning | Rule |
| --- | --- |
| Green | Modeled increase greater than 2% |
| Yellow | Absolute difference up to 2%, or modeled decline greater than 2% and below 5% |
| Orange | Modeled decline from 5% up to, but excluding, 15% |
| Red | Modeled decline of 15% or more |

These configurable values are illustrative screening thresholds. Review imagery quality, model applicability, seasonality, and uncertainty before interpreting the result. A potential modeled decline calls for corroboration and field verification. Whole-area stock, rates, and carbon accounting require additional methods and independent evidence.
