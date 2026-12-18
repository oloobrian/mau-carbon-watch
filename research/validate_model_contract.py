"""Validate an authorized local booster and an explicitly reviewed deployment contract."""
import argparse
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

from app.config import get_settings
from app.errors import MonitoringError
from app.model.predict import load_meta, load_model


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--contract", required=True, type=Path)
    parser.add_argument("--artifact", required=True, type=Path)
    args = parser.parse_args()
    settings = get_settings()
    settings.model_meta_path = str(args.contract.resolve())
    settings.model_path = str(args.artifact.resolve())
    load_meta.cache_clear()
    load_model.cache_clear()
    try:
        contract = load_meta()
        model = load_model()
    except MonitoringError as error:
        parser.exit(1, f"Compatibility check failed: {error}\n")
    print("Declared model version:", contract.model_version)
    print("Feature order:", ", ".join(model.feature_names))
    print("Declared target unit:", contract.target_unit)
    print("Artifact checksum and declared interface verified.")
    print("Scientific parity and target-area evidence must be reviewed separately.")


if __name__ == "__main__":
    main()
