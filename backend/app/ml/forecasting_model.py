
"""Random Forest model for household energy forecasting."""

from pathlib import Path
from typing import Optional

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.utils.validation import check_is_fitted

from backend.app.ml.feature_engineering import EnergyFeatureEngineer


class EnergyForecastingModel:
    """Train and use a Random Forest household energy forecasting model."""

    MODEL_FILENAME = "energy_forecasting_model.joblib"

    def __init__(
        self,
        n_estimators: int = 200,
        random_state: int = 42,
    ):
        if n_estimators < 1:
            raise ValueError("n_estimators must be at least 1.")

        self.n_estimators = n_estimators
        self.random_state = random_state

        self.model = RandomForestRegressor(
            n_estimators=self.n_estimators,
            random_state=self.random_state,
            min_samples_leaf=2,
            n_jobs=-1,
        )

        self.is_trained = False

    @staticmethod
    def _validate_features(dataframe: pd.DataFrame) -> pd.DataFrame:
        """Validate and extract model input features."""

        if not isinstance(dataframe, pd.DataFrame):
            raise TypeError("Input must be a pandas DataFrame.")

        if dataframe.empty:
            raise ValueError("Input dataset cannot be empty.")

        missing_columns = (
            set(EnergyFeatureEngineer.FEATURE_COLUMNS)
            - set(dataframe.columns)
        )

        if missing_columns:
            raise ValueError(
                f"Missing feature columns: {sorted(missing_columns)}"
            )

        features = dataframe[
            EnergyFeatureEngineer.FEATURE_COLUMNS
        ].copy()

        features = features.apply(pd.to_numeric, errors="coerce")

        if features.isna().any().any():
            raise ValueError("Features contain missing or invalid values.")

        if not np.isfinite(features.to_numpy(dtype=float)).all():
            raise ValueError("Features contain non-finite values.")

        return features

    def train(self, dataframe: pd.DataFrame):
        """Train the model using engineered features and target values."""

        if not isinstance(dataframe, pd.DataFrame):
            raise TypeError("Training input must be a pandas DataFrame.")

        if "target_energy_kwh" not in dataframe.columns:
            raise ValueError("Training data must contain target_energy_kwh.")

        if len(dataframe) < 2:
            raise ValueError("At least two training observations are required.")

        features = self._validate_features(dataframe)

        targets = pd.to_numeric(
            dataframe["target_energy_kwh"],
            errors="coerce",
        )

        if targets.isna().any():
            raise ValueError("Target values contain missing or invalid values.")

        if not np.isfinite(targets.to_numpy(dtype=float)).all():
            raise ValueError("Target values contain non-finite values.")

        if (targets < 0).any():
            raise ValueError("Energy targets cannot be negative.")

        self.model.fit(features, targets)
        self.is_trained = True

        return self

    def predict(self, dataframe: pd.DataFrame) -> np.ndarray:
        """Predict household energy consumption in kWh."""

        if not self.is_trained:
            raise RuntimeError("The forecasting model has not been trained.")

        features = self._validate_features(dataframe)

        predictions = self.model.predict(features)

        # Energy consumption cannot be negative.
        return np.maximum(predictions, 0.0)

    def get_feature_importance(self) -> dict[str, float]:
        """Return the relative importance of each input feature."""

        if not self.is_trained:
            raise RuntimeError("The forecasting model has not been trained.")

        return dict(
            zip(
                EnergyFeatureEngineer.FEATURE_COLUMNS,
                self.model.feature_importances_,
            )
        )

    def save(self, path: Optional[str] = None) -> Path:
        """Save the trained model to disk."""

        if not self.is_trained:
            raise RuntimeError("Cannot save an untrained model.")

        model_path = (
            Path(path)
            if path
            else Path(__file__).parent / "models" / self.MODEL_FILENAME
        )

        model_path.parent.mkdir(parents=True, exist_ok=True)

        joblib.dump(
            {
                "model": self.model,
                "n_estimators": self.n_estimators,
                "random_state": self.random_state,
            },
            model_path,
        )

        return model_path

    @classmethod
    def load(cls, path: str):
        """Load a previously saved forecasting model."""

        model_path = Path(path)

        if not model_path.is_file():
            raise FileNotFoundError(
                f"Forecasting model not found: {model_path}"
            )

        saved_data = joblib.load(model_path)

        instance = cls(
            n_estimators=saved_data["n_estimators"],
            random_state=saved_data["random_state"],
        )

        instance.model = saved_data["model"]

        check_is_fitted(instance.model)
        instance.is_trained = True

        return instance
