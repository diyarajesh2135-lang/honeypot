"""Experiment history Pydantic schemas."""

from typing import List, Dict, Any, Optional
from datetime import datetime
from pydantic import BaseModel


class ExperimentSummary(BaseModel):
    id: str
    topology_id: str
    algorithm: str
    budget: int
    best_fitness: float
    created_at: datetime


class ExperimentDetail(BaseModel):
    id: str
    topology_id: str
    algorithm: str
    budget: int
    best_fitness: float
    best_placement: List[str]
    fitness_history: List[Dict[str, Any]]
    baseline_comparison: Optional[Dict[str, Any]] = None
    params: Dict[str, Any]
    created_at: datetime
