# Model

Place your trained XGBoost booster here as `xgboost_model.json` in XGBoost's JSON format.
If you use a different filename, set `model_file` in `model_meta.json`.

Set `feature_order`, `carbon_factors`, and `pixel_area_ha` in `model_meta.json` to match
your training pipeline. The inference code expects an above-ground biomass prediction in
tonnes per pixel. Without a local model, the API falls back to synthetic demo results.
