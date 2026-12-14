"""Monthly median Sentinel-2 surface-reflectance composites with cloud masking.

Cloud masking uses the SCL band. If you trained with the s2cloudless / cs+ collection,
swap `mask_s2_scl` for that method so inference matches training.
"""
from app.gee.indices import add_indices

S2_SR = "COPERNICUS/S2_SR_HARMONIZED"
# SCL classes to drop: 3 cloud shadow, 8 cloud medium, 9 cloud high, 10 cirrus, 11 snow
_BAD_SCL = [3, 8, 9, 10, 11]


def mask_s2_scl(img):
    import ee
    scl = img.select("SCL")
    mask = ee.Image.constant(1)
    for cls in _BAD_SCL:
        mask = mask.And(scl.neq(cls))
    return img.updateMask(mask)


def monthly_median(boundary, start: str, end: str):
    """Cloud-masked monthly median composite with the 7 index bands, scaled to 0-1."""
    import ee
    coll = (
        ee.ImageCollection(S2_SR)
        .filterBounds(boundary)
        .filterDate(start, end)
        .filter(ee.Filter.lt("CLOUDY_PIXEL_PERCENTAGE", 60))
        .map(mask_s2_scl)
        .map(lambda im: im.divide(10000).copyProperties(im, im.propertyNames()))
    )
    composite = coll.median().clip(boundary)
    return add_indices(composite)


def feature_stack(img, index_order: list[str]):
    """Select index bands in the exact order the model expects."""
    return img.select(index_order)


# Diverging red→yellow→green ramp (RdYlGn): red = vegetation loss, green = gain.
_CHANGE_PALETTE = ["#d73027", "#fee08b", "#1a9850"]


def ndvi_change_tile_url(boundary, prev_start, prev_end, curr_start, curr_end,
                         vmin: float = -0.2, vmax: float = 0.2) -> str:
    """Leaflet XYZ tile URL for the per-pixel NDVI change (current − previous).

    A vegetation-change PROXY for the carbon gain/loss hotspot map (Phase 2): the XGBoost
    model can't run inside GEE, so we render NDVI difference server-side via getMapId.
    """
    prev = monthly_median(boundary, prev_start, prev_end).select("NDVI")
    curr = monthly_median(boundary, curr_start, curr_end).select("NDVI")
    diff = curr.subtract(prev).clip(boundary)
    vis = {"min": vmin, "max": vmax, "palette": _CHANGE_PALETTE}
    return diff.getMapId(vis)["tile_fetcher"].url_format
