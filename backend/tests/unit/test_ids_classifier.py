"""Unit tests for IDS classifier model and probability estimation."""

import numpy as np
import pandas as pd
from app.core.ids_classifier import ids_classifier
from app.core.data_loader import node_detection_estimator
from app.config import settings


def test_ids_classifier_is_trained_and_predicts_valid_probabilities():
    assert ids_classifier.is_trained, "IDS Classifier should be trained and loaded."
    assert settings.MODEL_PATH.exists()

    # Load 5 sample rows from test.parquet
    test_path = settings.PROCESSED_DATA_DIR / "test.parquet"
    assert test_path.exists(), "test.parquet must exist."
    test_df = pd.read_parquet(test_path).head(5)

    probs = ids_classifier.predict_attack_probability(test_df)
    assert isinstance(probs, np.ndarray)
    assert len(probs) == 5

    # Check probabilities are strictly in [0.0, 1.0]
    for p in probs:
        assert 0.0 <= p <= 1.0


def test_node_detection_estimator():
    node_ids = ["0", "1", "2", "3"]
    capabilities = node_detection_estimator.compute_node_detection_capabilities(
        node_ids=node_ids,
        samples_per_node=20,
        seed=42,
    )
    assert len(capabilities) == len(node_ids)
    for nid, d_v in capabilities.items():
        assert nid in node_ids
        assert 0.0 <= d_v <= 1.0
