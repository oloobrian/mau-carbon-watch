# Synthetic field-data schema

The example below shows a join-friendly structure. Every value is invented, and the coordinates are outside the study area. The monitoring app takes regions and periods, so this table is a documentation example for an upstream research workflow.

```csv
plot_id,observation_type,measurement_date,longitude,latitude,crs,plot_area_ha,agb_t,source_version
SIM-P001,synthetic,2024-03-04,0.001,0.001,EPSG:4326,0.04,2.5,illustration-v1
SIM-P002,synthetic,2024-06-19,0.002,0.003,EPSG:4326,0.04,3.1,illustration-v1
```

Use stable record and plot keys if a plot is measured more than once. Preserve source coordinates and document confirmed reprojection before creating WGS84 geometry. Validate date formats and axis order, and keep plot area and biomass units explicit. Add boundary version, observation/extraction dates, scene counts, and flags with derived features. Use an explicit observation type for measured, generated, modeled-reference, and synthetic records. Treat missing features as missing, including when geography or cloud masking causes an export failure.

The [feature observation schema](schemas/feature-observation.schema.json), [synthetic feature examples](samples/synthetic-features.json) and [backend-generated synthetic comparison fixtures](samples/synthetic-comparisons.json) are available for reproducibility and software tests. The examples contain no measured observations or trained-model outputs. See the [research framework](../research/README.md).
