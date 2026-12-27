"""Genetic Algorithm optimizer for honeypot placement under budget constraints."""

import random
from typing import Callable, Dict, List, Any, Tuple, Optional
from app.core.fitness import evaluate_placement_fitness


def repair_chromosome(
    chromosome: List[int],
    budget: int,
    rng: random.Random,
) -> List[int]:
    """Exact budget repair operator.
    
    In combinatorial subset-selection under a fixed budget k, crossover and mutation
    inevitably produce individuals with sum(x_v) != k.
    This repair operator enforces sum(x_v) == k exactly:
    - If sum > k: randomly flips excess 1-bits to 0.
    - If sum < k: randomly flips deficit 0-bits to 1.
    This guarantees all explored chromosomes reside in the feasible solution space.
    """
    repaired = list(chromosome)
    current_active = sum(repaired)

    if current_active > budget:
        # Excess honeypots: randomly select and disable
        active_indices = [i for i, bit in enumerate(repaired) if bit == 1]
        excess_count = current_active - budget
        to_flip = rng.sample(active_indices, excess_count)
        for idx in to_flip:
            repaired[idx] = 0
    elif current_active < budget:
        # Deficit honeypots: randomly select and activate
        inactive_indices = [i for i, bit in enumerate(repaired) if bit == 0]
        deficit_count = min(budget - current_active, len(inactive_indices))
        to_flip = rng.sample(inactive_indices, deficit_count)
        for idx in to_flip:
            repaired[idx] = 1

    return repaired


def repair_chromosome_cost(
    chromosome: List[int],
    costs: List[float],
    cost_budget: float,
    rng: random.Random,
) -> List[int]:
    """Cost-budget repair: drop random honeypots until feasible, then randomly fill leftover budget."""
    repaired = list(chromosome)
    active = [i for i, bit in enumerate(repaired) if bit == 1]
    rng.shuffle(active)
    total = sum(costs[i] for i in active)
    while total > cost_budget + 1e-9 and active:
        i = active.pop()
        repaired[i] = 0
        total -= costs[i]
    inactive = [i for i, bit in enumerate(repaired) if bit == 0]
    rng.shuffle(inactive)
    for i in inactive:
        if total + costs[i] <= cost_budget + 1e-9:
            repaired[i] = 1
            total += costs[i]
    return repaired


def swap_local_search(
    chromosome: List[int],
    evaluate: Callable[[List[int]], float],
    max_passes: int = 3,
) -> Tuple[List[int], float]:
    """Best-improvement hill climbing over add / drop / swap moves.

    `evaluate` must return 0.0 (or lower) for infeasible chromosomes, so moves that break the
    count or cost budget are never accepted. Returns the improved chromosome and its fitness.
    """
    current = list(chromosome)
    current_fit = evaluate(current)
    for _ in range(max_passes):
        active = [i for i, b in enumerate(current) if b]
        inactive = [i for i, b in enumerate(current) if not b]
        best_move: Optional[List[int]] = None
        best_fit = current_fit + 1e-9
        candidates: List[List[int]] = []
        for j in inactive:
            add = list(current)
            add[j] = 1
            candidates.append(add)
        for i in active:
            drop = list(current)
            drop[i] = 0
            candidates.append(drop)
            for j in inactive:
                swap = list(drop)
                swap[j] = 1
                candidates.append(swap)
        for cand in candidates:
            f = evaluate(cand)
            if f > best_fit:
                best_fit, best_move = f, cand
        if best_move is None:
            break
        current, current_fit = best_move, best_fit
    return current, current_fit


def initialize_population(
    pop_size: int,
    num_nodes: int,
    budget: int,
    rng: random.Random,
) -> List[List[int]]:
    """Initializes population with valid binary chromosomes having exactly `budget` ones."""
    population: List[List[int]] = []
    for _ in range(pop_size):
        chromosome = [0] * num_nodes
        chosen_indices = rng.sample(range(num_nodes), min(budget, num_nodes))
        for idx in chosen_indices:
            chromosome[idx] = 1
        population.append(chromosome)
    return population


def tournament_selection(
    population: List[List[int]],
    fitnesses: List[float],
    tournament_size: int,
    rng: random.Random,
) -> List[int]:
    """Selects the best individual from a random tournament subset."""
    selected_indices = rng.sample(range(len(population)), tournament_size)
    best_idx = max(selected_indices, key=lambda idx: fitnesses[idx])
    return list(population[best_idx])


def uniform_crossover(
    parent1: List[int],
    parent2: List[int],
    crossover_rate: float,
    budget: int,
    rng: random.Random,
    repair_fn: Optional[Callable[[List[int]], List[int]]] = None,
) -> Tuple[List[int], List[int]]:
    """Performs uniform crossover between two parents, followed by budget repair."""
    if rng.random() > crossover_rate:
        return list(parent1), list(parent2)

    child1 = []
    child2 = []
    for b1, b2 in zip(parent1, parent2):
        if rng.random() < 0.5:
            child1.append(b1)
            child2.append(b2)
        else:
            child1.append(b2)
            child2.append(b1)

    if repair_fn is None:
        child1 = repair_chromosome(child1, budget, rng)
        child2 = repair_chromosome(child2, budget, rng)
    else:
        child1, child2 = repair_fn(child1), repair_fn(child2)
    return child1, child2


def bit_flip_mutation(
    chromosome: List[int],
    mutation_rate: float,
    budget: int,
    rng: random.Random,
    repair_fn: Optional[Callable[[List[int]], List[int]]] = None,
) -> List[int]:
    """Mutates bits with probability mutation_rate, followed by budget repair."""
    mutated = []
    has_mutated = False
    for bit in chromosome:
        if rng.random() < mutation_rate:
            mutated.append(1 - bit)
            has_mutated = True
        else:
            mutated.append(bit)

    if has_mutated:
        if repair_fn is not None:
            return repair_fn(mutated)
        return repair_chromosome(mutated, budget, rng)
    return mutated


def run_genetic_algorithm(
    topology_data: Dict[str, Any],
    attack_paths: List[Dict[str, Any]],
    budget: int,
    population_size: int = 50,
    generations: int = 50,
    mutation_rate: float = 0.05,
    crossover_rate: float = 0.8,
    tournament_size: int = 3,
    elitism_count: int = 2,
    seed: int = 42,
    cost_budget: Optional[float] = None,
    overlap_penalty: float = 0.0,
    initial_placements: Optional[List[List[str]]] = None,
    local_search: bool = False,
    local_search_interval: int = 5,
) -> Dict[str, Any]:
    """Runs Genetic Algorithm optimization to find optimal honeypot placement.

    With cost_budget set, the constraint is Sum(cost_v * x_v) <= cost_budget (node["cost"]) and
    `budget` is ignored; overlap_penalty is forwarded to the fitness function.

    initial_placements: optional lists of node IDs (e.g. a greedy solution) injected into the
    initial population (after repair). With elitism this makes the GA a memetic refinement:
    it can never end worse than the best injected placement.

    local_search: every `local_search_interval` generations (and on the last) the generation's
    best individual is refined by add/drop/swap hill climbing (a memetic GA), which helps most on
    large graphs where plain crossover/mutation under-searches.
    """
    rng = random.Random(seed)
    nodes = topology_data["nodes"]
    num_nodes = len(nodes)
    node_ids = [str(n["id"]) for n in nodes]

    constrained = cost_budget is not None
    if not constrained and (budget <= 0 or budget > num_nodes):
        raise ValueError(f"Budget {budget} must be between 1 and {num_nodes}.")

    repair_fn: Optional[Callable[[List[int]], List[int]]] = None
    if constrained:
        costs = [float(n.get("cost", 1.0)) for n in nodes]
        if min(costs) > cost_budget:
            raise ValueError("cost_budget is smaller than the cheapest honeypot.")
        repair_fn = lambda c: repair_chromosome_cost(c, costs, cost_budget, rng)  # noqa: E731
        population = [repair_fn([0] * num_nodes) for _ in range(population_size)]
    else:
        # 1. Initialize feasible population
        population = initialize_population(population_size, num_nodes, budget, rng)
    
    if initial_placements:
        index = {nid: i for i, nid in enumerate(node_ids)}
        for k, placement in enumerate(initial_placements[:population_size]):
            chrom = [0] * num_nodes
            for nid in placement:
                chrom[index[str(nid)]] = 1
            if repair_fn is not None:
                chrom = repair_fn(chrom)
            else:
                chrom = repair_chromosome(chrom, budget, rng)
            population[k] = chrom

    fitness_history: List[Dict[str, Any]] = []
    best_overall_fitness = -1.0
    best_overall_chromosome: List[int] = []

    def evaluate(chrom: List[int]) -> float:
        return evaluate_placement_fitness(
            chrom, topology_data, attack_paths, budget,
            cost_budget=cost_budget, overlap_penalty=overlap_penalty,
        )

    # 2. Generational evolution loop
    for gen in range(generations):
        # Evaluate fitness for all individuals
        fitnesses = [
            evaluate_placement_fitness(
                ind, topology_data, attack_paths, budget,
                cost_budget=cost_budget, overlap_penalty=overlap_penalty,
            )
            for ind in population
        ]

        # Find best in current generation
        gen_best_fitness = max(fitnesses)
        gen_best_idx = fitnesses.index(gen_best_fitness)
        gen_best_chromosome = population[gen_best_idx]

        if local_search and ((gen + 1) % local_search_interval == 0 or gen == generations - 1):
            refined, refined_fit = swap_local_search(gen_best_chromosome, evaluate)
            if refined_fit > gen_best_fitness + 1e-9:
                population[gen_best_idx] = refined
                fitnesses[gen_best_idx] = refined_fit
                gen_best_fitness, gen_best_chromosome = refined_fit, refined

        if gen_best_fitness > best_overall_fitness:
            best_overall_fitness = gen_best_fitness
            best_overall_chromosome = list(gen_best_chromosome)

        fitness_history.append({
            "generation": gen + 1,
            "best_fitness": round(gen_best_fitness, 6),
            "avg_fitness": round(sum(fitnesses) / len(fitnesses), 6),
        })

        # 3. Elitism: preserve top-N individuals
        sorted_indices = sorted(range(len(population)), key=lambda i: fitnesses[i], reverse=True)
        new_population = [list(population[i]) for i in sorted_indices[:elitism_count]]

        # 4. Produce offspring for remainder of population
        while len(new_population) < population_size:
            parent1 = tournament_selection(population, fitnesses, tournament_size, rng)
            parent2 = tournament_selection(population, fitnesses, tournament_size, rng)

            child1, child2 = uniform_crossover(parent1, parent2, crossover_rate, budget, rng, repair_fn)
            child1 = bit_flip_mutation(child1, mutation_rate, budget, rng, repair_fn)
            child2 = bit_flip_mutation(child2, mutation_rate, budget, rng, repair_fn)

            new_population.append(child1)
            if len(new_population) < population_size:
                new_population.append(child2)

        population = new_population

    # Extract chosen honeypot node IDs
    best_honeypot_ids = [
        node_ids[i] for i, bit in enumerate(best_overall_chromosome) if bit == 1
    ]

    return {
        "algorithm": "GA",
        "budget": budget,
        "best_fitness": round(best_overall_fitness, 6),
        "best_placement": best_honeypot_ids,
        "best_chromosome": best_overall_chromosome,
        "fitness_history": fitness_history,
        "generations_completed": generations,
        "parameters": {
            "population_size": population_size,
            "generations": generations,
            "mutation_rate": mutation_rate,
            "crossover_rate": crossover_rate,
            "tournament_size": tournament_size,
            "elitism_count": elitism_count,
            "seed": seed,
            "cost_budget": cost_budget,
            "overlap_penalty": overlap_penalty,
            "local_search": local_search,
        },
    }
