"""Baseline honeypot placement strategies for scientific comparison."""

import random
from itertools import combinations
from math import comb
import networkx as nx
import numpy as np
from typing import Dict, List, Any, Optional
from app.core.fitness import evaluate_placement_fitness
from app.core.network_topology import to_networkx_graph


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


def _check_budget(num_nodes: int, budget: int) -> None:
    if budget <= 0 or budget > num_nodes:
        raise ValueError(f"Budget {budget} must be between 1 and {num_nodes}.")


def run_betweenness_baseline(
    topology_data: Dict[str, Any],
    attack_paths: List[Dict[str, Any]],
    budget: int,
) -> Dict[str, Any]:
    """Selects top-k nodes by betweenness centrality (ties broken by node id)."""
    _check_budget(len(topology_data["nodes"]), budget)
    G = to_networkx_graph(topology_data)
    bc = nx.betweenness_centrality(G)
    ranked = sorted(bc, key=lambda n: (-bc[n], n))
    top_k_ids = [str(n) for n in ranked[:budget]]
    fitness = evaluate_placement_fitness(top_k_ids, topology_data, attack_paths, budget)
    return {
        "algorithm": "betweenness",
        "budget": budget,
        "fitness": round(fitness, 6),
        "placement": top_k_ids,
    }


def run_greedy_baseline(
    topology_data: Dict[str, Any],
    attack_paths: List[Dict[str, Any]],
    budget: int,
) -> Dict[str, Any]:
    """Greedy marginal-gain selection.

    The objective is monotone submodular in the placement set, so greedy is guaranteed
    to reach at least (1 - 1/e) of the optimum. It is the strongest cheap baseline.
    """
    node_ids = [str(n["id"]) for n in topology_data["nodes"]]
    _check_budget(len(node_ids), budget)
    selected: List[str] = []
    current = 0.0
    for _ in range(budget):
        best_node, best_score = None, -1.0
        for nid in node_ids:
            if nid in selected:
                continue
            score = evaluate_placement_fitness(selected + [nid], topology_data, attack_paths, budget)
            if score > best_score + 1e-12:
                best_node, best_score = nid, score
        selected.append(best_node)
        current = best_score
    return {
        "algorithm": "greedy",
        "budget": budget,
        "fitness": round(current, 6),
        "placement": selected,
    }


def run_exact_baseline(
    topology_data: Dict[str, Any],
    attack_paths: List[Dict[str, Any]],
    budget: int,
    max_combinations: int = 200_000,
) -> Optional[Dict[str, Any]]:
    """Brute-force optimum. Returns None when C(n, k) exceeds max_combinations."""
    node_ids = [str(n["id"]) for n in topology_data["nodes"]]
    _check_budget(len(node_ids), budget)
    if comb(len(node_ids), budget) > max_combinations:
        return None
    best_score, best = -1.0, []
    for combo in combinations(node_ids, budget):
        score = evaluate_placement_fitness(list(combo), topology_data, attack_paths, budget)
        if score > best_score:
            best_score, best = score, list(combo)
    return {
        "algorithm": "exact",
        "budget": budget,
        "fitness": round(best_score, 6),
        "placement": best,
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
    betweenness_res = run_betweenness_baseline(topology_data, attack_paths, budget)
    greedy_res = run_greedy_baseline(topology_data, attack_paths, budget)
    exact_res = run_exact_baseline(topology_data, attack_paths, budget)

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
        "betweenness": {
            "fitness": betweenness_res["fitness"],
            "placement": betweenness_res["placement"],
        },
        "greedy": {
            "fitness": greedy_res["fitness"],
            "placement": greedy_res["placement"],
        },
        # None when the instance is too large for brute force
        "exact": (
            {"fitness": exact_res["fitness"], "placement": exact_res["placement"]}
            if exact_res
            else None
        ),
    }
