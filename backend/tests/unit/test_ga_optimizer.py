"""Unit tests for the Genetic Algorithm optimizer and repair operator."""

import random
from app.core.ga_optimizer import (
    repair_chromosome,
    initialize_population,
    run_genetic_algorithm,
)
from app.core.network_topology import generate_synthetic_network
from app.core.attack_simulation import simulate_attack_paths
from app.core.baselines import run_random_baseline


def test_repair_operator_strict_budget_enforcement():
    """Verifies that the repair operator strictly enforces sum(x_v) == k across 1,000 randomized cases."""
    rng = random.Random(42)
    chromosome_length = 50
    budget = 6

    for _ in range(1000):
        # Generate arbitrary bitstring with random number of active bits (from 0 to 50)
        random_bits = [rng.choice([0, 1]) for _ in range(chromosome_length)]
        repaired = repair_chromosome(random_bits, budget=budget, rng=rng)

        # Must have exactly length 50 and exactly 6 ones
        assert len(repaired) == chromosome_length
        assert sum(repaired) == budget


def test_initialize_population():
    """Verifies population initialization creates individuals respecting the exact budget."""
    rng = random.Random(42)
    pop = initialize_population(pop_size=30, num_nodes=40, budget=5, rng=rng)
    assert len(pop) == 30
    for ind in pop:
        assert len(ind) == 40
        assert sum(ind) == 5


def test_ga_optimizer_run_and_convergence():
    """Runs GA on a synthetic topology and verifies valid results and convergence."""
    topo = generate_synthetic_network(num_nodes=25, seed=42)
    paths = simulate_attack_paths(topo, num_paths=8, seed=42)
    budget = 4

    result = run_genetic_algorithm(
        topology_data=topo,
        attack_paths=paths,
        budget=budget,
        population_size=30,
        generations=25,
        mutation_rate=0.05,
        crossover_rate=0.8,
        seed=42,
    )

    assert result["algorithm"] == "GA"
    assert result["budget"] == budget
    assert len(result["best_placement"]) == budget
    assert 0.0 <= result["best_fitness"] <= 1.0
    assert len(result["fitness_history"]) == 25

    # Convergence check: generation N best fitness should be >= generation 1 best fitness
    first_gen_fitness = result["fitness_history"][0]["best_fitness"]
    final_gen_fitness = result["fitness_history"][-1]["best_fitness"]
    assert final_gen_fitness >= first_gen_fitness

    # GA best fitness should be >= random baseline mean
    random_base = run_random_baseline(topo, paths, budget, num_trials=50, seed=42)
    assert result["best_fitness"] >= random_base["mean_fitness"]


def test_swap_local_search_never_worsens_and_stays_feasible():
    from app.core.attack_simulation import simulate_attack_paths
    from app.core.fitness import evaluate_placement_fitness
    from app.core.ga_optimizer import swap_local_search
    from app.core.network_topology import generate_synthetic_network

    topo = generate_synthetic_network(num_nodes=20, seed=11)
    paths = simulate_attack_paths(topo, num_paths=8, seed=11)
    budget = 3
    chrom = [1, 1, 1] + [0] * 17

    def ev(c):
        return evaluate_placement_fitness(c, topo, paths, budget)

    improved, fit = swap_local_search(chrom, ev)
    assert fit >= ev(chrom)
    assert sum(improved) <= budget
    assert abs(fit - ev(improved)) < 1e-9
