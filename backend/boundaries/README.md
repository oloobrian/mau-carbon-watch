# Boundary inputs

The synthetic demo does not read geometry files. A live comparison requires an authorized WGS84 GeoJSON named for the region.

```text
entire_mau.geojson
eastern_mau.geojson
south_west_mau.geojson
transmara.geojson
maasai_mau.geojson
western_mau.geojson
southern_mau.geojson
```

Set `BOUNDARIES_DIR` to the approved directory. A file can contain a Polygon, MultiPolygon, Feature, or FeatureCollection. Coordinates are longitude and latitude. Multipart inputs retain their parts. Invalid or overlapping polygon topology is rejected. Validate topology, source edition, area, overlaps, and membership before deployment. The combined geometry should come from an approved union workflow. Supply data with documented usage rights and keep local geospatial files outside the release.
