# Boundaries

The synthetic demo can render without boundary files. For live mode, add GeoJSON files that you have permission to use. Keep local boundary files out of public release commits unless you have the right to redistribute them.

One GeoJSON per area, EPSG:4326 (lon, lat). Filenames (lowercase, spaces -> underscores):

    entire_mau.geojson      eastern_mau.geojson     south_west_mau.geojson
    transmara.geojson       maasai_mau.geojson      western_mau.geojson
    southern_mau.geojson

Each file may be a FeatureCollection, Feature, or bare Geometry (Polygon/MultiPolygon).

## Source
The original research setup used the **WDPA** (World Database on Protected Areas, WCMC). It used the Aug 2025
Kenya shapefile for the blocks, plus `Transmara` pulled from GEE `WCMC/WDPA/current/polygons`.
`entire_mau.geojson` is a MultiPolygon union of all block polygons (incl. Mau Narok).

Approximate areas (km²): South West Mau 841, Eastern Mau 661, Maasai Mau 463, Transmara
345, Western Mau 228, **Southern Mau 1.3**, entire complex ~2547.

## Caveats
- **Southern Mau** is only ~1.3 km² — that's the full extent of the WDPA-gazetted polygon,
  not a conversion error. If your MSc GIS data has a larger Southern Mau block boundary,
  drop it in here to replace `southern_mau.geojson`.
- WDPA gazetted areas may differ slightly from the MSc study blocks; swap any file if you
  have a more authoritative boundary.
