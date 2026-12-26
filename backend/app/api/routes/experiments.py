"""Experiments history API endpoints."""

import json
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.db.models import ExperimentModel
from app.schemas.experiments import ExperimentSummary, ExperimentDetail

router = APIRouter(prefix="/api/experiments", tags=["Experiments"])


@router.get("", response_model=List[ExperimentSummary])
def list_experiments(db: Session = Depends(get_db)):
    """Lists past optimization experiments ordered by creation time."""
    records = db.query(ExperimentModel).order_by(ExperimentModel.created_at.desc()).all()
    summaries = []
    for r in records:
        summaries.append(
            ExperimentSummary(
                id=r.id,
                topology_id=r.topology_id,
                algorithm=r.algorithm,
                budget=r.budget,
                best_fitness=r.best_fitness,
                created_at=r.created_at,
            )
        )
    return summaries


@router.get("/{experiment_id}", response_model=ExperimentDetail)
def get_experiment_detail(experiment_id: str, db: Session = Depends(get_db)):
    """Returns full details, parameters, convergence curve, and placements for an experiment."""
    r = db.query(ExperimentModel).filter(ExperimentModel.id == experiment_id).first()
    if not r:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Experiment '{experiment_id}' not found.",
        )

    return ExperimentDetail(
        id=r.id,
        topology_id=r.topology_id,
        algorithm=r.algorithm,
        budget=r.budget,
        best_fitness=r.best_fitness,
        best_placement=json.loads(r.best_placement),
        fitness_history=json.loads(r.fitness_history),
        baseline_comparison=json.loads(r.baseline_comparison) if r.baseline_comparison else None,
        params=json.loads(r.params_json),
        created_at=r.created_at,
    )
