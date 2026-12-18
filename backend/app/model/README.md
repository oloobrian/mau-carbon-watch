# Live model integration

The public app runs a synthetic comparison by default. Live predictions require an authorized XGBoost JSON artifact and a reviewed [model contract](../../../docs/feature-contract.md).

Set `MODEL_META_PATH` to the approved metadata file. Set `MODEL_PATH` if the booster lives outside that metadata directory. The loader verifies the artifact SHA-256 checksum and exact seven feature names and order. The target contract requires tonnes of biomass per modeled pixel. The original training target support and feature formulas must be independently verified. Configure and validate the declared model version, target, scaling, red-edge inputs, pixel area, and conversion factors. The [example contract](../../config/model_contract.example.json) deliberately leaves training parity unverified.

Live mode reports an error when model setup or parity is incomplete. Keep local artifacts and training evidence in authorized storage.
