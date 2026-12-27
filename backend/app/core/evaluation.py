"""Multi-seed evaluation of GA vs baselines with confidence intervals and significance tests."""

from typing import Any, Dict, List, Optional, Sequence
import numpy as np
from scipy import stats

from app.core.attack_simulation import simulate_attack_paths
from app.core.baselines import (
    run_betweenness_baseline,
    run_exact_baseline,
    run_greedy_baseline,
    run_highest_degree_baseline,
    run_random_baseline,
)
from app.core.constrained import (
    assign_costs,
    run_constrained_degree,
    run_constrained_exact,
    run_constrained_greedy,
    run_constrained_random,
)
from app.core.ga_optimizer import run_genetic_algorithm
from app.core.network_topology import generate_synthetic_network

METHODS = ["ga", "greedy", "betweenness", "degree", "random"]


def mean_ci(values: Sequence[float], confidence: float = 0.95) -> Dict[str, float]:
    """Mean with a Student-t confidence interval."""
    arr = np.asarray(values, dtype=float)
    n = len(arr)
    mean = float(arr.mean())
    if n < 2:
        return {"mean": mean, "std": 0.0, "ci_low": mean, "ci_high": mean, "n": n}
    sem = float(stats.sem(arr))
    half = float(stats.t.ppf((1 + confidence) / 2, n - 1) * sem)
    return {
        "mean": mean,
        "std": float(arr.std(ddof=1)),
        "ci_low": mean - half,
        "ci_high": mean + half,
        "n": n,
    }


def paired_wilcoxon(a: Sequence[float], b: Sequence[float]) -> Optional[float]:
    """Two-sided Wilcoxon signed-rank p-value; None if the samples are identical."""
    diffs = np.asarray(a, dtype=float) - np.asarray(b, dtype=float)
    if np.allclose(diffs, 0.0):
        return None
    return float(stats.wilcoxon(a, b).pvalue)


def _summarize(rows: List[Dict[str, float]], methods: List[str], ref: str = "ga"):
    summary = {m: mean_ci([r[m] for r in rows]) for m in methods}
    ga_scores = [r[ref] for r in rows]
    versus_ga = {}
    for m in methods:
        if m == ref:
            continue
        other = [r[m] for r in rows]
        versus_ga[m] = {
            "mean_diff_ga_minus_other": float(np.mean(np.subtract(ga_scores, other))),
            "ga_wins": int(sum(g > o + 1e-9 for g, o in zip(ga_scores, other))),
            "ties": int(sum(abs(g - o) <= 1e-9 for g, o in zip(ga_scores, other))),
            "ga_losses": int(sum(g < o - 1e-9 for g, o in zip(ga_scores, other))),
            "wilcoxon_p": paired_wilcoxon(ga_scores, other),
        }
    return summary, versus_ga


def evaluate_one_seed(
    seed: int,
    num_nodes: int,
    graph_type: str,
    budget: int,
    ga_params: Dict[str, Any],
    num_paths: int = 12,
    random_trials: int = 100,
    include_exact: bool = False,
    detection_capabilities: Optional[Dict[str, float]] = None,
) -> Dict[str, float]:
    topo = generate_synthetic_network(
        num_nodes=num_nodes,
        graph_type=graph_type,
        seed=seed,
        detection_capabilities=detection_capabilities,
    )
    paths = simulate_attack_paths(topo, num_paths=num_paths, seed=seed)
    ga = run_genetic_algorithm(topo, paths, budget=budget, seed=seed, **ga_params)
    row = {
        "ga": ga["best_fitness"],
        "greedy": run_greedy_baseline(topo, paths, budget)["fitness"],
        "betweenness": run_betweenness_baseline(topo, paths, budget)["fitness"],
        "degree": run_highest_degree_baseline(topo, paths, budget)["fitness"],
        "random": run_random_baseline(topo, paths, budget, num_trials=random_trials, seed=seed)["mean_fitness"],
    }
    if include_exact:
        exact = run_exact_baseline(topo, paths, budget)
        if exact:
            row["exact"] = exact["fitness"]
    return row


def run_multi_seed_evaluation(
    seeds: Sequence[int],
    num_nodes: int = 50,
    graph_type: str = "barabasi_albert",
    budget: int = 5,
    ga_params: Optional[Dict[str, Any]] = None,
    include_exact: bool = False,
    **kwargs: Any,
) -> Dict[str, Any]:
    """Runs every method on one fresh topology per seed and summarises the results.

    Each seed is an independent problem instance, so comparisons are paired by seed.
    """
    ga_params = ga_params or {}
    rows: List[Dict[str, float]] = [
        evaluate_one_seed(s, num_nodes, graph_type, budget, ga_params, include_exact=include_exact, **kwargs)
        for s in seeds
    ]
    methods = METHODS + (["exact"] if rows and all("exact" in r for r in rows) else [])
    summary, versus_ga = _summarize(rows, methods)

    return {
        "config": {
            "seeds": list(seeds),
            "num_nodes": num_nodes,
            "graph_type": graph_type,
            "budget": budget,
            "ga_params": ga_params,
        },
        "per_seed": rows,
        "summary": summary,
        "ga_vs_others": versus_ga,
    }


def evaluate_constrained_seed(
    seed: int,
    num_nodes: int,
    graph_type: str,
    cost_budget: float,
    overlap_penalty: float,
    ga_params: Dict[str, Any],
    num_paths: int = 12,
    random_trials: int = 100,
    include_exact: bool = False,
) -> Dict[str, float]:
    topo = assign_costs(generate_synthetic_network(num_nodes=num_nodes, graph_type=graph_type, seed=seed), seed=seed)
    paths = simulate_attack_paths(topo, num_paths=num_paths, seed=seed)
    ga = run_genetic_algorithm(
        topo, paths, budget=num_nodes, seed=seed, cost_budget=cost_budget, overlap_penalty=overlap_penalty, **ga_params
    )
    greedy = run_constrained_greedy(topo, paths, cost_budget, overlap_penalty)
    seeded = run_genetic_algorithm(
        topo, paths, budget=num_nodes, seed=seed, cost_budget=cost_budget, overlap_penalty=overlap_penalty,
        initial_placements=[greedy["placement"]], **ga_params,
    )
    ga_ls = run_genetic_algorithm(
        topo, paths, budget=num_nodes, seed=seed, cost_budget=cost_budget, overlap_penalty=overlap_penalty,
        local_search=True, **ga_params,
    )
    row = {
        "ga": ga["best_fitness"],
        "ga_ls": ga_ls["best_fitness"],
        "ga_seeded": seeded["best_fitness"],
        "greedy": greedy["fitness"],
        "degree": run_constrained_degree(topo, paths, cost_budget, overlap_penalty)["fitness"],
        "random": run_constrained_random(topo, paths, cost_budget, overlap_penalty, random_trials, seed)["mean_fitness"],
    }
    if include_exact:
        ex = run_constrained_exact(topo, paths, cost_budget, overlap_penalty)
        if ex:
            row["exact"] = ex["fitness"]
    return row


def run_constrained_evaluation(
    seeds: Sequence[int],
    num_nodes: int = 50,
    graph_type: str = "barabasi_albert",
    cost_budget: float = 10.0,
    overlap_penalty: float = 0.5,
    ga_params: Optional[Dict[str, Any]] = None,
    include_exact: bool = False,
    **kwargs: Any,
) -> Dict[str, Any]:
    """Multi-seed GA vs baselines under node costs (total-cost budget) and overlap penalty."""
    ga_params = ga_params or {}
    rows = [
        evaluate_constrained_seed(
            s, num_nodes, graph_type, cost_budget, overlap_penalty, ga_params, include_exact=include_exact, **kwargs
        )
        for s in seeds
    ]
    methods = ["ga", "ga_ls", "ga_seeded", "greedy", "degree", "random"] + (
        ["exact"] if rows and all("exact" in r for r in rows) else []
    )
    summary, versus_ga = _summarize(rows, methods)
    _, versus_seeded = _summarize(rows, methods, ref="ga_seeded")
    return {
        "config": {
            "seeds": list(seeds),
            "num_nodes": num_nodes,
            "graph_type": graph_type,
            "cost_budget": cost_budget,
            "overlap_penalty": overlap_penalty,
            "ga_params": ga_params,
        },
        "per_seed": rows,
        "summary": summary,
        "ga_vs_others": versus_ga,
        "ga_seeded_vs_others": versus_seeded,
    }
