"""Genetic Algorithm optimization API endpoints."""

import json
import uuid
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.db.models import TopologyModel, ExperimentModel
from app.schemas.optimize import OptimizationRequest, OptimizationResponse
from app.core.attack_simulation import simulate_attack_paths
from app.core.ga_optimizer import run_genetic_algorithm
from app.core.baselines import compare_all_strategies

router = APIRouter(prefix="/api/optimize", tags=["Optimization"])


@router.post("", response_model=OptimizationResponse, status_code=status.HTTP_200_OK)
def optimize_honeypot_placement(
    req: OptimizationRequest,
    db: Session = Depends(get_db),
):
    """Runs Genetic Algorithm to find optimal honeypot placement under budget constraints,

    computes baseline benchmarks, persists the experiment to DB, and returns results.
    """
    # 1. Fetch topology
    db_topo = db.query(TopologyModel).filter(TopologyModel.id == req.topology_id).first()
    if not db_topo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Topology with ID '{req.topology_id}' not found.",
        )

    topology_data = json.loads(db_topo.graph_json)
    num_nodes = topology_data["num_nodes"]

    # 2. Validate budget
    if req.budget <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Budget must be greater than zero.",
        )
    if req.budget > num_nodes:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Budget ({req.budget}) cannot exceed total network nodes ({num_nodes}).",
        )

    # 3. Simulate attack paths
    try:
        attack_paths = simulate_attack_paths(
            topology_data=topology_data,
            num_paths=12,
            seed=req.seed,
        )
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate attack paths: {str(exc)}",
        )

    # 4. Run Genetic Algorithm
    try:
        ga_results = run_genetic_algorithm(
            topology_data=topology_data,
            attack_paths=attack_paths,
            budget=req.budget,
            population_size=req.population_size,
            generations=req.generations,
            mutation_rate=req.mutation_rate,
            crossover_rate=req.crossover_rate,
            seed=req.seed,
        )
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Optimization failed: {str(exc)}",
        )

    # 5. Compute comparative baselines (Random, Degree)
    comparison = compare_all_strategies(
        topology_data=topology_data,
        attack_paths=attack_paths,
        budget=req.budget,
        ga_fitness=ga_results["best_fitness"],
        ga_placement=ga_results["best_placement"],
        seed=req.seed,
    )

    experiment_id = str(uuid.uuid4())
    params = {
        "budget": req.budget,
        "population_size": req.population_size,
        "generations": req.generations,
        "mutation_rate": req.mutation_rate,
        "crossover_rate": req.crossover_rate,
        "seed": req.seed,
    }

    # 6. Persist experiment to database
    db_exp = ExperimentModel(
        id=experiment_id,
        topology_id=req.topology_id,
        algorithm="GA",
        budget=req.budget,
        params_json=json.dumps(params),
        best_placement=json.dumps(ga_results["best_placement"]),
        best_fitness=ga_results["best_fitness"],
        fitness_history=json.dumps(ga_results["fitness_history"]),
        baseline_comparison=json.dumps(comparison),
    )
    db.add(db_exp)
    db.commit()

    return {
        "experiment_id": experiment_id,
        "topology_id": req.topology_id,
        "algorithm": "GA",
        "budget": req.budget,
        "best_fitness": ga_results["best_fitness"],
        "best_placement": ga_results["best_placement"],
        "fitness_history": ga_results["fitness_history"],
        "baseline_comparison": comparison,
        "parameters": params,
    }
