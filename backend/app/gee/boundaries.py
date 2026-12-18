"""Load authorized WGS84 GeoJSON boundaries without discarding feature parts."""

import json
from math import isfinite
from pathlib import Path

from app.config import get_settings
from app.errors import MonitoringError


def boundary_path(area_type: str, block: str | None) -> Path:
    slug = "entire_mau" if area_type == "entire_mau" else (block or "").lower().replace(" ", "_")
    return Path(get_settings().boundaries_dir) / f"{slug}.geojson"


def _polygons(data: dict) -> list:
    if not isinstance(data, dict):
        raise MonitoringError("The boundary must contain valid Polygon or MultiPolygon geometry.")
    kind = data.get("type")
    if kind == "FeatureCollection":
        features = data.get("features")
        if not isinstance(features, list) or not features:
            raise MonitoringError("The boundary feature collection is empty or invalid.")
        return [polygon for feature in features for polygon in _polygons(feature)]
    if kind == "Feature":
        return _polygons(data.get("geometry"))
    coordinates = data.get("coordinates")
    if kind == "Polygon" and isinstance(coordinates, list):
        return [coordinates]
    if kind == "MultiPolygon" and isinstance(coordinates, list) and coordinates:
        return coordinates
    raise MonitoringError("The boundary must contain valid Polygon or MultiPolygon geometry.")


def _positions(polygons: list):
    for polygon in polygons:
        if not isinstance(polygon, list) or not polygon:
            raise MonitoringError("The boundary contains an empty polygon.")
        for ring in polygon:
            if not isinstance(ring, list) or len(ring) < 4 or ring[0] != ring[-1]:
                raise MonitoringError("The boundary contains an invalid or unclosed polygon ring.")
            for point in ring:
                if not isinstance(point, list) or len(point) < 2:
                    raise MonitoringError("The boundary contains an invalid coordinate.")
                lon, lat = point[:2]
                if not (
                    type(lon) in (int, float)
                    and type(lat) in (int, float)
                    and isfinite(lon)
                    and isfinite(lat)
                    and -180 <= lon <= 180
                    and -90 <= lat <= 90
                ):
                    raise MonitoringError("The boundary coordinates must be WGS84 longitude and latitude.")
                yield lon, lat


def load_boundary(area_type: str, block: str | None) -> tuple[dict, list[list[float]]] | None:
    path = boundary_path(area_type, block)
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return None
    except (OSError, ValueError):
        raise MonitoringError("The selected boundary could not be read as GeoJSON.") from None
    polygons = _polygons(data)
    if not polygons:
        raise MonitoringError("The boundary has no polygon geometries.")
    lons, lats = zip(*_positions(polygons))
    geometry = {"type": "Polygon", "coordinates": polygons[0]} if len(polygons) == 1 else {
        "type": "MultiPolygon", "coordinates": polygons,
    }
    # Overlapping components and self-intersecting rings make a comparison's
    # spatial support ambiguous. Require an approved, valid boundary instead
    # of silently repairing research geometry.
    from shapely.errors import GEOSException
    from shapely.geometry import shape

    try:
        polygon = shape(geometry)
        if polygon.is_empty or not polygon.is_valid or polygon.area <= 0:
            raise MonitoringError("The selected boundary has invalid polygon topology. Review the authorized geometry.")
    except (GEOSException, TypeError, ValueError):
        raise MonitoringError("The selected boundary has invalid polygon topology. Review the authorized geometry.") from None
    return geometry, [[min(lats), min(lons)], [max(lats), max(lons)]]
