# Reproducibility framework

These newly authored public examples support interface and scientific-method review. They contain no historical field coordinates, academic measurements, fitted models, cloud project identifiers or private scripts. The MSc research belongs to Onyango Fred Junior, and Brian Ochieng Oloo contributed technical research assistance and research software engineering.

## Run the examples

1. Install the pinned backend dependencies using the [deployment guide](../docs/deployment.md).
2. Inspect [synthetic feature observations](../data/samples/synthetic-features.json) and their [schema](../data/schemas/feature-observation.schema.json). The numbers are invented, dimensionless feature values and include an intentionally missing row. No biomass target is present.
3. With an authorized Earth Engine account, paste the [illustrative feature-extraction script](earth-engine/illustrative-feature-extraction.js) into the Code Editor. It compares both documented red-edge formulas on a generic public demonstration rectangle. It prints a small feature sample and makes no export or inference.
4. Run the local compatibility checker against an authorized artifact and reviewed contract:

```sh
python research/validate_model_contract.py --contract /path/to/approved-contract.json --artifact /path/to/approved-booster.json
```

The [example deployment contract](../backend/config/model_contract.example.json) deliberately fails live validation. The checker binds metadata to an exact artifact checksum and checks ordered feature names, target units and preprocessing declarations. Scientific approval requires primary training evidence in addition to structural validation.

## Scientific validation record

Use [the evaluation template](model-evaluation-template.md) to record an approved validation run, including observation identity, feature transforms, source and target units, reproducible splits, error metrics and spatial/temporal applicability. The [scientific validation findings](../docs/scientific-validation.md) distinguish confirmed interface details from unresolved methodology. Keep case-level results and provenance manifests in authorized private storage.
