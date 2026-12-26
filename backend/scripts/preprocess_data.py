"""Preprocessing script for CICIDS2017 dataset."""

import os
import glob
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
import joblib

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"
MODELS_DIR = Path(__file__).resolve().parent.parent / "models"


def preprocess_cicids2017(
    sample_per_file: int = 25000,
    random_seed: int = 42,
):
    """Loads, cleans, balances, splits, scales, and exports CICIDS2017 dataset."""
    print("=" * 60)
    print("PHASE 2: PREPROCESSING CICIDS2017 DATASET")
    print("=" * 60)

    csv_files = list(RAW_DIR.glob("**/*.csv"))
    if not csv_files:
        raise FileNotFoundError(f"No CSV files found in {RAW_DIR}")

    print(f"Found {len(csv_files)} CSV files in {RAW_DIR}:")
    for f in csv_files:
        print(f" - {f.name}")

    dfs = []
    total_raw_rows = 0

    for f in csv_files:
        print(f"\nReading {f.name}...")
        # Read CSV with encoding error handling
        df_chunk = pd.read_csv(f, encoding="utf-8", low_memory=False)
        total_raw_rows += len(df_chunk)

        # 1. Clean column names (strip leading/trailing whitespace)
        df_chunk.columns = [c.strip() for c in df_chunk.columns]

        # 2. Identify label column
        if "Label" not in df_chunk.columns:
            print(f"Warning: 'Label' column missing in {f.name}, skipping.")
            continue

        # Clean label strings and remove replacement chars
        df_chunk["Label"] = df_chunk["Label"].astype(str).str.strip()
        df_chunk["Label"] = df_chunk["Label"].apply(lambda s: s.encode("ascii", "ignore").decode("ascii").strip())
        df_chunk["Label"] = df_chunk["Label"].replace({
            "Web Attack  XSS": "Web Attack - XSS",
            "Web Attack  Sql Injection": "Web Attack - Sql Injection",
            "Web Attack  Brute Force": "Web Attack - Brute Force",
            "Web Attack": "Web Attack",
        })

        # 3. Stratified sample per file to maintain all diverse attack classes while keeping processing fast
        if len(df_chunk) > sample_per_file:
            # Prioritize attack samples
            attacks = df_chunk[df_chunk["Label"].str.upper() != "BENIGN"]
            benign = df_chunk[df_chunk["Label"].str.upper() == "BENIGN"]

            # Keep all attacks if <= sample_per_file // 2, otherwise sample
            n_attack = min(len(attacks), sample_per_file // 2)
            n_benign = min(len(benign), sample_per_file - n_attack)

            sampled_parts = []
            if n_attack > 0:
                sampled_parts.append(attacks.sample(n=n_attack, random_state=random_seed))
            if n_benign > 0:
                sampled_parts.append(benign.sample(n=n_benign, random_state=random_seed))

            df_chunk = pd.concat(sampled_parts, ignore_index=True)

        dfs.append(df_chunk)

    print(f"\nConcatenating sampled data from all files (scanned {total_raw_rows} raw rows)...")
    full_df = pd.concat(dfs, ignore_index=True)
    print(f"Initial combined rows: {len(full_df)}")

    # 4. Remove duplicate rows
    initial_len = len(full_df)
    full_df = full_df.drop_duplicates()
    print(f"Removed {initial_len - len(full_df)} duplicate rows. Remaining: {len(full_df)}")

    # 5. Clean numeric columns & handle Inf / NaN
    print("Cleaning numeric features and handling Inf / NaN values...")
    label_series = full_df["Label"].copy()
    feature_df = full_df.drop(columns=["Label"])

    # Convert all feature columns to numeric
    for col in feature_df.columns:
        feature_df[col] = pd.to_numeric(feature_df[col], errors="coerce")

    # Replace Inf with NaN
    feature_df = feature_df.replace([np.inf, -np.inf], np.nan)

    # Reattach label
    feature_df["Label"] = label_series

    # Drop rows with NaN (CICIDS2017 has only ~0.05% NaN rows in Flow Bytes/s)
    cleaned_df = feature_df.dropna()
    print(f"Rows after dropping NaN/Inf values: {len(cleaned_df)}")

    # 6. Binary label creation
    cleaned_df["is_attack"] = (cleaned_df["Label"].str.upper() != "BENIGN").astype(int)
    cleaned_df["attack_type"] = cleaned_df["Label"]

    # 7. Identify feature columns
    drop_cols = ["Label", "attack_type", "is_attack"]
    feature_cols = [c for c in cleaned_df.columns if c not in drop_cols]
    
    # Remove zero-variance columns if any
    stds = cleaned_df[feature_cols].std()
    constant_cols = stds[stds == 0].index.tolist()
    if constant_cols:
        print(f"Dropping {len(constant_cols)} constant (zero-variance) columns: {constant_cols}")
        feature_cols = [c for c in feature_cols if c not in constant_cols]

    print(f"Selected {len(feature_cols)} network flow features for ML classification.")

    # 8. Stratified train/test split BEFORE scaling (to prevent data leakage)
    print("\nSplitting into stratified Train (80%) and Test (20%) sets...")
    train_df, test_df = train_test_split(
        cleaned_df,
        test_size=0.20,
        random_state=random_seed,
        stratify=cleaned_df["is_attack"],
    )

    # 9. Fit StandardScaler on TRAINING SET ONLY
    print("Fitting StandardScaler on training data...")
    scaler = StandardScaler()
    train_scaled_features = scaler.fit_transform(train_df[feature_cols])
    test_scaled_features = scaler.transform(test_df[feature_cols])

    # Reconstruct scaled DataFrames
    train_processed = pd.DataFrame(train_scaled_features, columns=feature_cols, index=train_df.index)
    train_processed["is_attack"] = train_df["is_attack"].values
    train_processed["attack_type"] = train_df["attack_type"].values

    test_processed = pd.DataFrame(test_scaled_features, columns=feature_cols, index=test_df.index)
    test_processed["is_attack"] = test_df["is_attack"].values
    test_processed["attack_type"] = test_df["attack_type"].values

    # 10. Save to parquet and persist scaler & feature list
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    MODELS_DIR.mkdir(parents=True, exist_ok=True)

    train_path = PROCESSED_DIR / "train.parquet"
    test_path = PROCESSED_DIR / "test.parquet"
    train_processed.to_parquet(train_path, index=False)
    test_processed.to_parquet(test_path, index=False)

    scaler_meta = {
        "scaler": scaler,
        "feature_cols": feature_cols,
    }
    joblib.dump(scaler_meta, MODELS_DIR / "scaler.pkl")

    print("\n" + "=" * 60)
    print("PREPROCESSING COMPLETE - REAL DATASET STATISTICS:")
    print("=" * 60)
    print(f"Total processed samples: {len(cleaned_df)}")
    print(f"Training split: {len(train_processed)} samples")
    print(f"  - Benign: {(train_processed['is_attack'] == 0).sum()} ({(train_processed['is_attack'] == 0).mean():.1%})")
    print(f"  - Attack: {(train_processed['is_attack'] == 1).sum()} ({(train_processed['is_attack'] == 1).mean():.1%})")
    print(f"Test split: {len(test_processed)} samples")
    print(f"  - Benign: {(test_processed['is_attack'] == 0).sum()} ({(test_processed['is_attack'] == 0).mean():.1%})")
    print(f"  - Attack: {(test_processed['is_attack'] == 1).sum()} ({(test_processed['is_attack'] == 1).mean():.1%})")
    print("\nAttack classes represented:")
    for atype, count in cleaned_df["attack_type"].value_counts().items():
        safe_atype = str(atype).encode("ascii", "ignore").decode("ascii").strip()
        print(f"  - {safe_atype}: {count}")
    print(f"\nArtifacts saved:")
    print(f"  - {train_path} ({train_path.stat().st_size // (1024*1024)} MB)")
    print(f"  - {test_path} ({test_path.stat().st_size // (1024*1024)} MB)")
    print(f"  - {MODELS_DIR / 'scaler.pkl'}")
    print("=" * 60)
    return True


if __name__ == "__main__":
    preprocess_cicids2017()
