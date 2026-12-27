"""Tests for cost-budgeted placement and the overlap penalty."""

from app.core.attack_simulation import simulate_attack_paths
from app.core.constrained import (
    assign_costs,
    run_constrained_degree,
    run_constrained_exact,
    run_constrained_greedy,
)
from app.core.fitness import evaluate_placement_fitness
from app.core.ga_optimizer import repair_chromosome_cost, run_genetic_algorithm
from app.core.network_topology import generate_synthetic_network
import random


def _setup(n=14, seed=5):
    topo = assign_costs(generate_synthetic_network(num_nodes=n, seed=seed), seed=seed)
    return topo, simulate_attack_paths(topo, num_paths=8, seed=seed)


def test_assign_costs_range_and_determinism():
    topo, _ = _setup()
    again = assign_costs(generate_synthetic_network(num_nodes=14, seed=5), seed=5)
    assert [n["cost"] for n in topo["nodes"]] == [n["cost"] for n in again["nodes"]]
    assert all(1 <= n["cost"] <= 5 for n in topo["nodes"])


def test_cost_budget_violation_scores_zero():
    topo, paths = _setup()
    expensive = [n["id"] for n in topo["nodes"]]
    assert evaluate_placement_fitness(expensive, topo, paths, 99, cost_budget=3.0) == 0.0


def test_default_behaviour_unchanged_by_new_params():
    topo, paths = _setup()
    sel = [topo["nodes"][0]["id"], topo["nodes"][3]["id"]]
    base = evaluate_placement_fitness(sel, topo, paths, 2)
    assert base == evaluate_placement_fitness(sel, topo, paths, 2, cost_budget=None, overlap_penalty=0.0)


def test_overlap_penalty_only_lowers_clustered_pairs():
    topo, paths = _setup()
    e = topo["edges"][0]
    pair = [e["source"], e["target"]]
    plain = evaluate_placement_fitness(pair, topo, paths, 2)
    penal = evaluate_placement_fitness(pair, topo, paths, 2, overlap_penalty=0.8)
    assert penal <= plain
    assert penal < plain or plain == 0.0


def test_repair_chromosome_cost_feasible_and_maximal():
    rng = random.Random(0)
    costs = [1, 2, 3, 4, 5, 1, 2, 3]
    for _ in range(50):
        chrom = [rng.randint(0, 1) for _ in costs]
        rep = repair_chromosome_cost(chrom, costs, 7, rng)
        spent = sum(c for c, b in zip(costs, rep) if b)
        assert spent <= 7
        assert all(spent + c > 7 for c, b in zip(costs, rep) if not b)  # nothing else fits


def test_ga_cost_mode_feasible_and_seeded_not_worse_than_greedy():
    topo, paths = _setup()
    cb, rho = 6.0, 0.7
    greedy = run_constrained_greedy(topo, paths, cb, rho)
    res = run_genetic_algorithm(
        topo, paths, budget=14, population_size=20, generations=15, seed=1,
        cost_budget=cb, overlap_penalty=rho, initial_placements=[greedy["placement"]],
    )
    cost = {n["id"]: n["cost"] for n in topo["nodes"]}
    assert sum(cost[i] for i in res["best_placement"]) <= cb
    assert res["best_fitness"] >= greedy["fitness"] - 1e-6


def test_exact_dominates_heuristics():
    topo, paths = _setup(n=12)
    cb, rho = 6.0, 0.7
    exact = run_constrained_exact(topo, paths, cb, rho)
    assert exact["fitness"] >= run_constrained_greedy(topo, paths, cb, rho)["fitness"] - 1e-9
    assert exact["fitness"] >= run_constrained_degree(topo, paths, cb, rho)["fitness"] - 1e-9
