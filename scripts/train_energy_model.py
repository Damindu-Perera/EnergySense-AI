
"""Run the EnergySense AI household forecasting training pipeline."""

import json
import logging
import sys

from backend.app.ml.training_pipeline import (
    EnergyForecastingPipeline,
    InsufficientTrainingDataError,
)


def main() -> int:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
    )

    print("\n" + "=" * 55)
    print("       ENERGYSENSE AI - MODEL TRAINING")
    print("=" * 55)

    pipeline = EnergyForecastingPipeline(
        minimum_samples=30,
        test_size=0.2,
    )

    try:
        print("\nRetrieving historical energy data from InfluxDB...")
        print("Preparing household energy dataset...")
        print("Engineering forecasting features...")
        print("Checking training data quality...")

        result = pipeline.run(
            start="-30d",
            window="1h",
        )

        print("\nMODEL TRAINING COMPLETED")
        print("=" * 55)
        print(json.dumps(result, indent=4, default=str))

        print("\nModel saved successfully.")
        return 0

    except InsufficientTrainingDataError as error:
        print("\nINSUFFICIENT HISTORICAL DATA")
        print("-" * 55)
        print(str(error))
        print("\nContinue collecting telemetry and try again later.")
        return 2

    except Exception:
        logging.exception("Energy forecasting training failed.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
