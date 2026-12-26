"""Baseline honeypot placement strategies for scientific comparison."""

import random
import numpy as np
from typing import Dict, List, Any
from app.core.fitness import evaluate_placement_fitness


def run_random_baseline(
    topology_data: Dict[str, Any],
    attack_paths: List[Dict[str, Any]],
    budget: int,
    num_trials: int = 100,
    seed: int = 42,
) -> Dict[str, Any]:
    """Evaluates random honeypot placement across multiple Monte Carlo trials.
    
    Returns empirical mean, standard deviation, min, max fitness, and best random placement.
    """
    rng = random.Random(seed)
    nodes = topology_data["nodes"]
    node_ids = [str(n["id"]) for n in nodes]
    num_nodes = len(node_ids)

    if budget <= 0 or budget > num_nodes:
        raise ValueError(f"Budget {budget} must be between 1 and {num_nodes}.")

    trial_scores: List[float] = []
    best_score = -1.0
    best_placement: List[str] = []

    for _ in range(num_trials):
        selected = rng.sample(node_ids, budget)
        fitness = evaluate_placement_fitness(selected, topology_data, attack_paths, budget)
        trial_scores.append(fitness)
        if fitness > best_score:
            best_score = fitness
            best_placement = list(selected)

    mean_score = float(np.mean(trial_scores))
    std_score = float(np.std(trial_scores))

    return {
        "algorithm": "random",
        "budget": budget,
        "mean_fitness": round(mean_score, 6),
        "std_fitness": round(std_score, 6),
        "min_fitness": round(float(np.min(trial_scores)), 6),
        "max_fitness": round(float(np.max(trial_scores)), 6),
        "best_placement": best_placement,
        "num_trials": num_trials,
    }


def run_highest_degree_baseline(
    topology_data: Dict[str, Any],
    attack_paths: List[Dict[str, Any]],
    budget: int,
) -> Dict[str, Any]:
    """Selects top-k nodes by highest network degree centrality."""
    nodes = topology_data["nodes"]
    num_nodes = len(nodes)

    if budget <= 0 or budget > num_nodes:
        raise ValueError(f"Budget {budget} must be between 1 and {num_nodes}.")

    # Sort nodes by degree descending
    sorted_nodes = sorted(nodes, key=lambda n: n.get("degree", 0), reverse=True)
    top_k_ids = [str(n["id"]) for n in sorted_nodes[:budget]]

    fitness = evaluate_placement_fitness(top_k_ids, topology_data, attack_paths, budget)

    return {
        "algorithm": "degree",
        "budget": budget,
        "fitness": round(fitness, 6),
        "placement": top_k_ids,
    }


def compare_all_strategies(
    topology_data: Dict[str, Any],
    attack_paths: List[Dict[str, Any]],
    budget: int,
    ga_fitness: float,
    ga_placement: List[str],
    seed: int = 42,
) -> Dict[str, Any]:
    """Generates comparative analysis between GA and all benchmark baselines."""
    random_res = run_random_baseline(topology_data, attack_paths, budget, num_trials=100, seed=seed)
    degree_res = run_highest_degree_baseline(topology_data, attack_paths, budget)

    return {
        "ga": {
            "fitness": round(ga_fitness, 6),
            "placement": ga_placement,
        },
        "random": {
            "mean_fitness": random_res["mean_fitness"],
            "std_fitness": random_res["std_fitness"],
            "max_fitness": random_res["max_fitness"],
            "min_fitness": random_res["min_fitness"],
            "best_placement": random_res["best_placement"],
        },
        "degree": {
            "fitness": degree_res["fitness"],
            "placement": degree_res["placement"],
        },
    }
