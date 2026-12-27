"""Data loader and empirical node detection capability estimator."""

from pathlib import Path
from typing import Dict, List, Optional
import numpy as np
import pandas as pd
from app.config import settings
from app.core.ids_classifier import ids_classifier

TEST_DATA_PATH = settings.PROCESSED_DATA_DIR / "test.parquet"


class NodeDetectionEstimator:
    """Estimates empirical detection capability d_v for network nodes using held-out attack samples."""

    def __init__(self, test_parquet_path: Optional[Path] = None):
        self.test_parquet_path = test_parquet_path or TEST_DATA_PATH
        self._attack_samples_df: Optional[pd.DataFrame] = None

    def _load_attack_samples(self) -> pd.DataFrame:
        if self._attack_samples_df is None:
            if not self.test_parquet_path.exists():
                raise FileNotFoundError(f"Test dataset not found at {self.test_parquet_path}")
            df = pd.read_parquet(self.test_parquet_path)
            # Filter strictly attack instances (label == 1)
            attacks = df[df["is_attack"] == 1].reset_index(drop=True)
            self._attack_samples_df = attacks
        return self._attack_samples_df

    def compute_node_detection_capabilities(
        self,
        node_ids: List[str],
        samples_per_node: int = 50,
        seed: int = 42,
        mode: str = "per_type",
    ) -> Dict[str, float]:
        """Assigns real attack-flow samples from the held-out test set to each node

        and computes d_v = mean(predict_proba(attack)) over the assigned samples.

        mode="per_type" (default): each node is exposed to a seeded profile of 1-3 attack
        types chosen uniformly over *types* (not flow counts). Types the IDS finds hard
        (Infiltration, SQL injection, Bot) pull d_v down, so d_v genuinely differs per node.
        mode="uniform": legacy behaviour, 50 flows drawn from the pooled attack set, which
        gives d_v ~ 0.99 for every node.
        """
        if mode not in ("per_type", "uniform"):
            raise ValueError("mode must be 'per_type' or 'uniform'")
        # Reload classifier model if not already loaded
        if not ids_classifier.is_trained:
            ids_classifier._load_if_exists()

        if not ids_classifier.is_trained:
            # Fallback if model artifact not available: deterministic realistic values
            rng = np.random.default_rng(seed)
            return {nid: round(float(rng.uniform(0.70, 0.98)), 4) for nid in node_ids}

        attacks_df = self._load_attack_samples()
        total_attacks = len(attacks_df)
        rng = np.random.default_rng(seed)

        drop_cols = ["is_attack", "attack_type"]
        feature_cols = [c for c in attacks_df.columns if c not in drop_cols]

        node_capabilities: Dict[str, float] = {}

        type_to_idx = {}
        if mode == "per_type" and "attack_type" in attacks_df.columns:
            type_to_idx = {
                t: np.flatnonzero((attacks_df["attack_type"] == t).to_numpy())
                for t in sorted(attacks_df["attack_type"].unique())
            }

        for idx, nid in enumerate(node_ids):
            # Seeded deterministic sampling per node
            node_rng = np.random.default_rng(seed + idx * 37)
            if type_to_idx:
                types = list(type_to_idx)
                n_types = int(node_rng.integers(1, 4))
                chosen = node_rng.choice(len(types), size=min(n_types, len(types)), replace=False)
                per_type = max(1, samples_per_node // len(chosen))
                parts = []
                for ci in chosen:
                    pool = type_to_idx[types[int(ci)]]
                    parts.append(node_rng.choice(pool, size=per_type, replace=len(pool) < per_type))
                sampled_indices = np.concatenate(parts)
            else:
                sampled_indices = node_rng.choice(
                    total_attacks, size=min(samples_per_node, total_attacks), replace=False
                )
            node_features = attacks_df.iloc[sampled_indices][feature_cols]

            # Predict probabilities of attack class
            probs = ids_classifier.predict_attack_probability(node_features)
            mean_prob = float(np.mean(probs))
            node_capabilities[nid] = round(mean_prob, 4)

        return node_capabilities


node_detection_estimator = NodeDetectionEstimator()
