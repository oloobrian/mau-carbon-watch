"""Vegetation indices — the SINGLE SOURCE OF TRUTH.

These formulas must match the ones used to train the carbon model exactly. If you change
one, retrain or you will silently corrupt predictions. Band names are Sentinel-2 SR
(harmonized) at surface reflectance scaled to reflectance (0-1) after dividing by 10000.

S2 bands used:
  B2 blue, B3 green, B4 red, B5 red-edge1, B6 red-edge2, B7 red-edge3,
  B8 NIR, B8A narrow-NIR, B11 SWIR1, B12 SWIR2
"""

# Feature order the model consumes. Keep in sync with app/model/model_meta.json.
INDEX_ORDER = ["NDVI", "EVI", "SAVI", "NDMI", "NBR", "CIre", "RENDVI"]


def add_indices(img):
    """Add the 7 vegetation-index bands to a scaled (0-1 reflectance) S2 image."""
    import ee
    ndvi = img.normalizedDifference(["B8", "B4"]).rename("NDVI")

    evi = img.expression(
        "2.5 * ((NIR - RED) / (NIR + 6*RED - 7.5*BLUE + 1))",
        {"NIR": img.select("B8"), "RED": img.select("B4"), "BLUE": img.select("B2")},
    ).rename("EVI")

    L = 0.5
    savi = img.expression(
        "((NIR - RED) / (NIR + RED + L)) * (1 + L)",
        {"NIR": img.select("B8"), "RED": img.select("B4"), "L": L},
    ).rename("SAVI")

    ndmi = img.normalizedDifference(["B8", "B11"]).rename("NDMI")
    nbr = img.normalizedDifference(["B8", "B12"]).rename("NBR")

    cire = img.expression(
        "(NIR / REDEDGE) - 1",
        {"NIR": img.select("B8"), "REDEDGE": img.select("B5")},
    ).rename("CIre")

    # Thesis-specific red-edge NDVI: (B7 - B6) / (B7 + B6). Reverse-engineered from the
    # training data (mean ~0.098); NOT the standard NDRE nd(B8,B5). Confirm against the
    # thesis R Markdown before trusting downstream numbers.
    rendvi = img.normalizedDifference(["B7", "B6"]).rename("RENDVI")

    return img.addBands([ndvi, evi, savi, ndmi, nbr, cire, rendvi])
