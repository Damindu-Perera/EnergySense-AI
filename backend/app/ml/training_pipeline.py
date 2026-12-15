
"""End-to-end training pipeline for household energy forecasting."""

from pathlib import Path
from typing import Optional

import pandas as pd

from backend.app.ml.data_preparation import EnergyDataPreparator
from backend.app.ml.evaluation import EnergyModelEvaluator
from backend.app.ml.feature_engineering import EnergyFeatureEngineer
from backend.app.ml.forecasting_model import EnergyForecastingModel


class InsufficientTrainingDataError(ValueError):
    """Raised when there are not enough usable observations to train."""


class EnergyForecastingPipeline:
    """Prepare data, evaluate a model, and save a final trained model."""

    def __init__(
        self,
        preparator: Optional[EnergyDataPreparator] = None,
        evaluator: Optional[EnergyModelEvaluator] = None,
        minimum_samples: int = 30,
        test_size: float = 0.2,
        model_path: Optional[str] = None,
    ):
        if minimum_samples < 3:
            raise ValueError("minimum_samples must be at least 3.")

        if not 0 < test_size < 1:
            raise ValueError("test_size must be greater than 0 and less than 1.")

        self.preparator = preparator or EnergyDataPreparator()
        self.evaluator = evaluator or EnergyModelEvaluator()
        self.minimum_samples = minimum_samples
        self.test_size = test_size
        self.model_path = model_path

    def run(
        self,
        start: str = "-30d",
        window: str = "1h",
    ) -> dict:
        """Run the complete training and evaluation workflow."""

        try:
            # 1. Retrieve cleaned, household-level hourly energy data.
            hourly_data = self.preparator.prepare_household_dataset(
                start=start,
                window=window,
            )

            if hourly_data.empty:
                raise InsufficientTrainingDataError(
                    "No historical household energy data is available."
                )

            # 2. Create features for one-hour-ahead predictions.
            features = EnergyFeatureEngineer.create_features(hourly_data)

            # 3. Check usable feature rows, not just raw telemetry records.
            if len(features) < self.minimum_samples:
                raise InsufficientTrainingDataError(
                    f"Only {len(features)} usable training samples are "
                    f"available. At least {self.minimum_samples} are required. "
                    "Collect more continuous hourly energy data."
                )

            # 4. Evaluate on a chronological holdout set.
            evaluation_model = EnergyForecastingModel()

            evaluation = self.evaluator.evaluate(
                model=evaluation_model,
                dataframe=features,
                test_size=self.test_size,
            )

            # 5. Train a separate final model on all available features.
            # The test set remains untouched during the evaluation above.
            final_model = EnergyForecastingModel()
            final_model.train(features)

            # 6. Save the final model for future API predictions.
            saved_path = final_model.save(self.model_path)

            return {
                "status": "success",
                "historical_samples": len(hourly_data),
                "feature_samples": len(features),
                "minimum_samples_required": self.minimum_samples,
                "training_samples": evaluation["train_samples"],
                "testing_samples": evaluation["test_samples"],
                "evaluation": {
                    "random_forest": evaluation["random_forest"],
                    "baseline": evaluation["baseline"],
                    "improvement": evaluation["improvement"],
                },
                "model_path": str(Path(saved_path)),
                "model_trained_on_all_features": final_model.is_trained,
                "data_start": str(hourly_data["time"].min()),
                "data_end": str(hourly_data["time"].max()),
            }

        finally:
            self.preparator.close()
