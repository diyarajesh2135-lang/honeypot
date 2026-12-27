"""Inference and model management wrapper for the trained IDS classifier."""

from pathlib import Path
from typing import Optional, Dict, Any, Union
import numpy as np
import pandas as pd
import joblib
from app.config import settings


class IDSClassifier:
    """Wrapper around trained RandomForest classifier for predicting intrusion probabilities."""

    def __init__(self, model_path: Optional[Path] = None, scaler_path: Optional[Path] = None):
        self.model_path = model_path or settings.MODEL_PATH
        self.scaler_path = scaler_path or (settings.MODELS_DIR / "scaler.pkl")
        self.model = None
        self.scaler = None
        self.feature_cols = None
        self._load_if_exists()

    def _load_if_exists(self) -> bool:
        if self.model_path.exists():
            data = joblib.load(self.model_path)
            if isinstance(data, dict):
                self.model = data.get("model")
                self.feature_cols = data.get("feature_cols")
                self.scaler = data.get("scaler")
            else:
                self.model = data
            if self.model is not None and hasattr(self.model, "verbose"):
                self.model.verbose = 0
            
            # Load scaler metadata if not packed with model
            if self.scaler is None and self.scaler_path.exists():
                s_data = joblib.load(self.scaler_path)
                if isinstance(s_data, dict):
                    self.scaler = s_data.get("scaler")
                    self.feature_cols = s_data.get("feature_cols")
            return True
        return False

    @property
    def is_trained(self) -> bool:
        return self.model is not None

    def predict_attack_probability(
        self,
        features: Union[pd.DataFrame, np.ndarray],
        already_scaled: bool = True,
    ) -> np.ndarray:
        """Computes predict_proba for the attack class (label=1).

        The model was trained on StandardScaler-transformed features. The processed
        parquet files are already scaled, hence ``already_scaled=True`` by default.
        Pass ``already_scaled=False`` for raw flow features so the saved scaler is applied.

        Returns array of probabilities in [0.0, 1.0].
        """
        if not self.is_trained:
            raise RuntimeError("IDS classifier model has not been trained or loaded yet.")

        if isinstance(features, pd.DataFrame):
            if self.feature_cols:
                # Ensure correct column ordering
                missing = [c for c in self.feature_cols if c not in features.columns]
                if missing:
                    raise ValueError(f"Features DataFrame missing required columns: {missing[:5]}")
                features = features[self.feature_cols].values
            else:
                features = features.values

        # If 1D, reshape to 2D
        if len(features.shape) == 1:
            features = features.reshape(1, -1)

        if not already_scaled:
            if self.scaler is None:
                raise RuntimeError("Raw features given but no fitted scaler is available.")
            features = self.scaler.transform(features)

        # Get probabilities for class 1 (ATTACK)
        probs = self.model.predict_proba(features)
        
        # Check class index for attack (1)
        classes = list(self.model.classes_)
        attack_idx = classes.index(1) if 1 in classes else 1
        return probs[:, attack_idx]


# Singleton instance
ids_classifier = IDSClassifier()
