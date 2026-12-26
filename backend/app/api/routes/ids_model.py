"""IDS Classifier API endpoints."""

import json
from fastapi import APIRouter, HTTPException, status
from app.config import settings
from app.core.ids_classifier import ids_classifier
from app.schemas.ids_model import ModelStatusResponse, TrainModelResponse

router = APIRouter(prefix="/api/ids-model", tags=["IDS Model"])


@router.get("/status", response_model=ModelStatusResponse)
def get_model_status():
    """Returns training status and held-out test evaluation metrics of the IDS classifier."""
    metrics = None
    if settings.METRICS_PATH.exists():
        try:
            with open(settings.METRICS_PATH, "r", encoding="utf-8") as f:
                metrics = json.load(f)
        except Exception:
            metrics = None

    is_trained = ids_classifier.is_trained or (settings.MODEL_PATH.exists() and metrics is not None)

    return {
        "trained": is_trained,
        "model_type": metrics.get("model_type", "RandomForestClassifier") if metrics else None,
        "dataset": metrics.get("dataset", "CICIDS2017") if metrics else None,
        "metrics": metrics,
    }


@router.post("/train", response_model=TrainModelResponse)
def train_model():
    """Triggers retraining of the Random Forest IDS model on the preprocessed CICIDS2017 dataset."""
    train_path = settings.PROCESSED_DATA_DIR / "train.parquet"
    if not train_path.exists():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Preprocessed dataset not found. Please run preprocessing first.",
        )

    try:
        from scripts.train_model import train_ids_model
        metrics = train_ids_model()
        ids_classifier._load_if_exists()
        return {
            "status": "success",
            "message": "IDS Random Forest classifier successfully trained on CICIDS2017.",
            "metrics": metrics,
        }
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Model training failed: {str(exc)}",
        )
