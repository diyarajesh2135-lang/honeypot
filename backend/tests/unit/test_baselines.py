"""Unit tests for baseline placement strategies."""

from app.core.network_topology import generate_synthetic_network
from app.core.attack_simulation import simulate_attack_paths
from app.core.baselines import (
    run_random_baseline,
    run_highest_degree_baseline,
    compare_all_strategies,
)


def test_highest_degree_baseline():
    topo = generate_synthetic_network(num_nodes=25, seed=42)
    paths = simulate_attack_paths(topo, num_paths=6, seed=42)
    budget = 3

    result = run_highest_degree_baseline(topo, paths, budget=budget)
    assert result["algorithm"] == "degree"
    assert result["budget"] == budget
    assert len(result["placement"]) == budget
    assert 0.0 <= result["fitness"] <= 1.0

    # Ensure the placement matches the actual top-3 degree nodes
    sorted_nodes = sorted(topo["nodes"], key=lambda n: n["degree"], reverse=True)
    expected_top_ids = [str(n["id"]) for n in sorted_nodes[:budget]]
    assert result["placement"] == expected_top_ids


def test_random_baseline():
    topo = generate_synthetic_network(num_nodes=25, seed=42)
    paths = simulate_attack_paths(topo, num_paths=6, seed=42)
    budget = 3

    result = run_random_baseline(topo, paths, budget=budget, num_trials=50, seed=42)
    assert result["algorithm"] == "random"
    assert result["budget"] == budget
    assert len(result["best_placement"]) == budget
    assert 0.0 <= result["mean_fitness"] <= 1.0
    assert result["std_fitness"] >= 0.0
    assert result["min_fitness"] <= result["mean_fitness"] <= result["max_fitness"]


def test_compare_all_strategies():
    topo = generate_synthetic_network(num_nodes=25, seed=42)
    paths = simulate_attack_paths(topo, num_paths=6, seed=42)
    budget = 3

    comparison = compare_all_strategies(
        topology_data=topo,
        attack_paths=paths,
        budget=budget,
        ga_fitness=0.85,
        ga_placement=["1", "2", "3"],
        seed=42,
    )
    assert "ga" in comparison
    assert "random" in comparison
    assert "degree" in comparison
    assert comparison["ga"]["fitness"] == 0.85
