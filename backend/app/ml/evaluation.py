
"""Evaluate household energy forecasting models."""

import math

import numpy as np
import pandas as pd
from sklearn.metrics import mean_absolute_error, root_mean_squared_error

from backend.app.ml.feature_engineering import EnergyFeatureEngineer
from backend.app.ml.forecasting_model import EnergyForecastingModel


class EnergyModelEvaluator:
    """Evaluate forecasting performance using chronological holdout data."""

    REQUIRED_COLUMNS = {
        "target_time",
        "target_energy_kwh",
        "lag_1",
        *EnergyFeatureEngineer.FEATURE_COLUMNS,
    }

    @staticmethod
    def split_data(
        dataframe: pd.DataFrame,
        test_size: float = 0.2,
    ) -> tuple[pd.DataFrame, pd.DataFrame]:
        """Split observations chronologically into training and testing sets."""

        if not isinstance(dataframe, pd.DataFrame):
            raise TypeError("Input must be a pandas DataFrame.")

        if not 0 < test_size < 1:
            raise ValueError("test_size must be greater than 0 and less than 1.")

        if dataframe.empty:
            raise ValueError("Evaluation dataset cannot be empty.")

        missing_columns = (
            EnergyModelEvaluator.REQUIRED_COLUMNS - set(dataframe.columns)
        )

        if missing_columns:
            raise ValueError(
                f"Dataset is missing required columns: {sorted(missing_columns)}"
            )

        data = dataframe.copy()

        data["target_time"] = pd.to_datetime(
            data["target_time"],
            utc=True,
            errors="coerce",
        )

        if data["target_time"].isna().any():
            raise ValueError("Dataset contains invalid target timestamps.")

        if data["target_time"].duplicated().any():
            raise ValueError("Dataset contains duplicate target timestamps.")

        data = data.sort_values("target_time").reset_index(drop=True)

        test_count = max(1, math.ceil(len(data) * test_size))
        train_count = len(data) - test_count

        if train_count < 2:
            raise ValueError(
                "At least two training observations and one test observation "
                "are required."
            )

        train_data = data.iloc[:train_count].copy()
        test_data = data.iloc[train_count:].copy()

        return train_data, test_data

    @staticmethod
    def _calculate_metrics(
        actual: np.ndarray,
        predicted: np.ndarray,
    ) -> dict[str, float]:
        """Calculate MAE and RMSE."""

        return {
            "mae": float(mean_absolute_error(actual, predicted)),
            "rmse": float(root_mean_squared_error(actual, predicted)),
        }

    def evaluate(
        self,
        model: EnergyForecastingModel,
        dataframe: pd.DataFrame,
        test_size: float = 0.2,
    ) -> dict:
        """Train on earlier observations and evaluate on later observations."""

        if not isinstance(model, EnergyForecastingModel):
            raise TypeError("model must be an EnergyForecastingModel instance.")

        train_data, test_data = self.split_data(dataframe, test_size)

        # The model only sees the training period.
        model.train(train_data)

        actual = test_data["target_energy_kwh"].to_numpy(dtype=float)

        # Random Forest predictions.
        predictions = model.predict(test_data)

        # Simple persistence baseline: next hour equals previous hour.
        baseline_predictions = test_data["lag_1"].to_numpy(dtype=float)

        if not np.isfinite(actual).all() or (actual < 0).any():
            raise ValueError("Actual energy values must be finite and non-negative.")

        if not np.isfinite(baseline_predictions).all():
            raise ValueError("Baseline predictions contain invalid values.")

        model_metrics = self._calculate_metrics(actual, predictions)
        baseline_metrics = self._calculate_metrics(
            actual,
            baseline_predictions,
        )

        baseline_mae = baseline_metrics["mae"]
        baseline_rmse = baseline_metrics["rmse"]

        mae_improvement = (
            ((baseline_mae - model_metrics["mae"]) / baseline_mae) * 100
            if baseline_mae > 0
            else None
        )

        rmse_improvement = (
            ((baseline_rmse - model_metrics["rmse"]) / baseline_rmse) * 100
            if baseline_rmse > 0
            else None
        )

        comparison = pd.DataFrame({
            "target_time": test_data["target_time"].to_numpy(),
            "actual_energy_kwh": actual,
            "random_forest_prediction_kwh": predictions,
            "baseline_prediction_kwh": baseline_predictions,
        })

        return {
            "train_samples": len(train_data),
            "test_samples": len(test_data),
            "training_start": train_data["target_time"].iloc[0],
            "training_end": train_data["target_time"].iloc[-1],
            "testing_start": test_data["target_time"].iloc[0],
            "testing_end": test_data["target_time"].iloc[-1],
            "random_forest": model_metrics,
            "baseline": baseline_metrics,
            "improvement": {
                "mae_percent": mae_improvement,
                "rmse_percent": rmse_improvement,
            },
            "comparison": comparison,
        }
