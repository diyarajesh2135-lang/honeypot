"""Baselines comparison API endpoints."""

import json
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.db.models import TopologyModel
from app.schemas.optimize import BaselineRunRequest, BaselineRunResponse
from app.core.attack_simulation import simulate_attack_paths
from app.core.baselines import (
    run_betweenness_baseline,
    run_exact_baseline,
    run_greedy_baseline,
    run_highest_degree_baseline,
    run_random_baseline,
)

router = APIRouter(prefix="/api/baselines", tags=["Baselines"])


@router.post("/run", response_model=BaselineRunResponse)
def run_baselines(req: BaselineRunRequest, db: Session = Depends(get_db)):
    """Runs baseline honeypot placement algorithms (Random, Degree) on a specified topology."""
    db_topo = db.query(TopologyModel).filter(TopologyModel.id == req.topology_id).first()
    if not db_topo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Topology with ID '{req.topology_id}' not found.",
        )

    topology_data = json.loads(db_topo.graph_json)
    num_nodes = topology_data["num_nodes"]

    if req.budget <= 0 or req.budget > num_nodes:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Budget {req.budget} must be between 1 and total nodes ({num_nodes}).",
        )

    attack_paths = simulate_attack_paths(topology_data=topology_data, seed=req.seed)
    results = {}

    if req.method in ("random", "all"):
        results["random"] = run_random_baseline(
            topology_data, attack_paths, req.budget, num_trials=req.num_trials, seed=req.seed
        )

    if req.method in ("degree", "all"):
        results["degree"] = run_highest_degree_baseline(
            topology_data, attack_paths, req.budget
        )

    if req.method in ("betweenness", "all"):
        results["betweenness"] = run_betweenness_baseline(topology_data, attack_paths, req.budget)

    if req.method in ("greedy", "all"):
        results["greedy"] = run_greedy_baseline(topology_data, attack_paths, req.budget)

    if req.method in ("exact", "all"):
        results["exact"] = run_exact_baseline(topology_data, attack_paths, req.budget)

    return {
        "topology_id": req.topology_id,
        "budget": req.budget,
        "method": req.method,
        "results": results,
    }
