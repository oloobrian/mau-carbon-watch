"""Load forest-block / complex boundaries and convert to ee.Geometry.

Drop GeoJSON files in backend/boundaries/. Filenames (case-insensitive, spaces->_):
  entire_mau.geojson, eastern_mau.geojson, south_west_mau.geojson, transmara.geojson,
  maasai_mau.geojson, western_mau.geojson, southern_mau.geojson
Each file is a FeatureCollection or Feature or bare Geometry (Polygon/MultiPolygon).
"""
import json
from pathlib import Path
from app.config import get_settings


def _slug(name: str) -> str:
    return name.strip().lower().replace(" ", "_")


def boundary_path(area_type: str, block: str | None) -> Path:
    d = Path(get_settings().boundaries_dir)
    name = "entire_mau" if area_type == "entire_mau" else _slug(block or "")
    return d / f"{name}.geojson"


def load_geojson_geometry(area_type: str, block: str | None) -> dict | None:
    p = boundary_path(area_type, block)
    if not p.exists():
        return None
    data = json.loads(p.read_text())
    if data.get("type") == "FeatureCollection":
        return data["features"][0]["geometry"]
    if data.get("type") == "Feature":
        return data["geometry"]
    return data  # assume bare geometry


def to_ee_geometry(area_type: str, block: str | None):
    """Return an ee.Geometry or None if the boundary file is missing."""
    import ee
    geom = load_geojson_geometry(area_type, block)
    if geom is None:
        return None
    return ee.Geometry(geom)


def _iter_lonlat(geom: dict):
    coords = geom.get("coordinates", [])
    if geom.get("type") == "Polygon":
        rings = coords
    elif geom.get("type") == "MultiPolygon":
        rings = [ring for poly in coords for ring in poly]
    else:
        return
    for ring in rings:
        for pt in ring:
            yield pt[0], pt[1]


def bounds_latlng(area_type: str, block: str | None) -> list[list[float]] | None:
    """Bounding box as [[south, west], [north, east]] for Leaflet fitBounds, or None."""
    geom = load_geojson_geometry(area_type, block)
    if geom is None:
        return None
    lons, lats = [], []
    for lon, lat in _iter_lonlat(geom):
        lons.append(lon)
        lats.append(lat)
    if not lons:
        return None
    return [[min(lats), min(lons)], [max(lats), max(lons)]]
