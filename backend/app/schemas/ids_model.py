"""IDS classifier Pydantic schemas."""

from typing import Optional, Dict, Any
from pydantic import BaseModel


class ModelStatusResponse(BaseModel):
    trained: bool
    model_type: Optional[str] = None
    dataset: Optional[str] = None
    metrics: Optional[Dict[str, Any]] = None


class TrainModelResponse(BaseModel):
    status: str
    message: str
    metrics: Dict[str, Any]
