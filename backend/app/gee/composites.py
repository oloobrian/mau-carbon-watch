"""Sentinel-2 surface reflectance composites for the deployed feature contract."""

from datetime import date, timedelta

from app.errors import MonitoringError
from app.gee.indices import add_indices

S2_SR = "COPERNICUS/S2_SR_HARMONIZED"
REFLECTANCE_DIVISOR = 10_000
SAMPLING_SCALE_M = 10
BAD_SCL_CLASSES = (3, 8, 9, 10, 11)


def mask_s2_scl(img):
    scl = img.select("SCL")
    mask = scl.neq(BAD_SCL_CLASSES[0])
    for classification in BAD_SCL_CLASSES[1:]:
        mask = mask.And(scl.neq(classification))
    return img.updateMask(mask)


def monthly_median(boundary, start: date, end: date, period: str):
    """Build a composite from inclusive dates and return its scene count and grid."""
    import ee

    collection = (
        ee.ImageCollection(S2_SR)
        .filterBounds(boundary)
        .filterDate(start.isoformat(), (end + timedelta(days=1)).isoformat())
        .filter(ee.Filter.lt("CLOUDY_PIXEL_PERCENTAGE", 60))
    )
    scene_count = int(collection.size().getInfo())
    if scene_count == 0:
        raise MonitoringError(f"No Sentinel-2 scenes passed the scene filter for the {period} period.")
    projection = ee.Image(collection.sort("system:index").first()).select("B2").projection()
    composite = (
        collection.map(mask_s2_scl)
        .map(lambda image: image.divide(REFLECTANCE_DIVISOR))
        .median()
        .clip(boundary)
    )
    return add_indices(composite), scene_count, projection
