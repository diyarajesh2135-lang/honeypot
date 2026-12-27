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
from app.core.baselines import compare_all_strategies, run_greedy_baseline
from app.core.constrained import (
    assign_costs,
    compare_constrained_strategies,
    run_constrained_greedy,
)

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

    constrained = req.cost_budget is not None
    node_costs = None
    if constrained:
        topology_data = assign_costs(topology_data, seed=req.seed)
        node_costs = {str(n["id"]): float(n["cost"]) for n in topology_data["nodes"]}
        if req.cost_budget < min(node_costs.values()):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="cost_budget is smaller than the cheapest honeypot.",
            )

    # 2. Validate budget
    if constrained:
        pass
    elif req.budget <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Budget must be greater than zero.",
        )
    if not constrained and req.budget > num_nodes:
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
        initial_placements = None
        if req.seed_with_greedy:
            if constrained:
                greedy = run_constrained_greedy(topology_data, attack_paths, req.cost_budget, req.overlap_penalty)
            else:
                greedy = run_greedy_baseline(topology_data, attack_paths, req.budget)
            initial_placements = [greedy["placement"]]
        ga_results = run_genetic_algorithm(
            topology_data=topology_data,
            attack_paths=attack_paths,
            budget=req.budget,
            cost_budget=req.cost_budget,
            overlap_penalty=req.overlap_penalty,
            local_search=req.local_search,
            initial_placements=initial_placements,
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
    if constrained:
        comparison = compare_constrained_strategies(
            topology_data, attack_paths, req.cost_budget, req.overlap_penalty,
            ga_fitness=ga_results["best_fitness"],
            ga_placement=ga_results["best_placement"],
            seed=req.seed,
        )
        effective_budget = len(ga_results["best_placement"])
    else:
        comparison = compare_all_strategies(
            topology_data=topology_data,
            attack_paths=attack_paths,
            budget=req.budget,
            ga_fitness=ga_results["best_fitness"],
            ga_placement=ga_results["best_placement"],
            seed=req.seed,
        )
        effective_budget = req.budget

    experiment_id = str(uuid.uuid4())
    params = {
        "budget": req.budget,
        "population_size": req.population_size,
        "generations": req.generations,
        "mutation_rate": req.mutation_rate,
        "crossover_rate": req.crossover_rate,
        "seed": req.seed,
        "cost_budget": req.cost_budget,
        "overlap_penalty": req.overlap_penalty,
        "local_search": req.local_search,
        "seed_with_greedy": req.seed_with_greedy,
    }

    # 6. Persist experiment to database
    db_exp = ExperimentModel(
        id=experiment_id,
        topology_id=req.topology_id,
        algorithm="GA",
        budget=effective_budget,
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
        "budget": effective_budget,
        "best_fitness": ga_results["best_fitness"],
        "best_placement": ga_results["best_placement"],
        "fitness_history": ga_results["fitness_history"],
        "baseline_comparison": comparison,
        "parameters": params,
        "node_costs": node_costs,
    }
