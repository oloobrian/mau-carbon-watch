"""Approximate XGBoost change with an Earth Engine Random Forest display layer."""

from app.model.predict import Comparison, carbon_density_factor

_CHANGE_PALETTE = ["#d73027", "#fee08b", "#1a9850"]


def carbon_change_tile_url(boundary, result: Comparison) -> str:
    import ee
    import numpy as np

    order = result.contract.feature_order
    n = result.coverage.paired_pixels
    selected = np.random.default_rng(17).choice(n, size=min(1200, n), replace=False)
    training = ee.FeatureCollection([
        ee.Feature(None, {**dict(zip(order, rows[i], strict=True)), "agb": float(predictions[i])})
        for rows, predictions in (
            (result.previous_rows, result.previous_agb),
            (result.current_rows, result.current_agb),
        )
        for i in selected
    ])
    model = (
        ee.Classifier.smileRandomForest(numberOfTrees=100, seed=17)
        .setOutputMode("REGRESSION")
        .train(training, "agb", order)
    )
    density = carbon_density_factor(result.contract)
    change = (
        result.current_image.classify(model)
        .subtract(result.previous_image.classify(model))
        .multiply(density)
        .clip(boundary)
    )
    vis = {"min": -10.0, "max": 10.0, "palette": _CHANGE_PALETTE}
    return change.getMapId(vis)["tile_fetcher"].url_format
