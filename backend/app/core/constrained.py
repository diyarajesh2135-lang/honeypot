"""Cost-constrained honeypot placement with overlap penalty: costs and baselines.

Used when each honeypot has a deployment cost and the budget is a total cost, and/or when
neighbouring honeypots weaken each other (see ``evaluate_placement_fitness``). Under these
conditions the objective is no longer monotone submodular, so greedy loses its guarantee.
"""

import random
from itertools import combinations
from typing import Any, Dict, List, Optional
import numpy as np

from app.core.fitness import evaluate_placement_fitness

EPS = 1e-9


def assign_costs(topology_data: Dict[str, Any], seed: int = 42, max_cost: int = 5) -> Dict[str, Any]:
    """Returns a copy of the topology with integer node["cost"] in 1..max_cost.

    Cost grows with degree (hubs are costlier to instrument) plus seeded jitter of +/-1.
    """
    rng = random.Random(seed)
    nodes = topology_data["nodes"]
    degs = [n.get("degree", 0) for n in nodes]
    lo, hi = min(degs), max(degs)
    span = max(1, hi - lo)
    new_nodes = []
    for n in nodes:
        base = 1 + round((max_cost - 1) * (n.get("degree", 0) - lo) / span)
        cost = int(min(max_cost, max(1, base + rng.choice([-1, 0, 0, 1]))))
        new_nodes.append({**n, "cost": cost})
    return {**topology_data, "nodes": new_nodes}


def _fit(sel: List[str], topo, paths, cost_budget, rho) -> float:
    return evaluate_placement_fitness(sel, topo, paths, len(sel) or 1, cost_budget=cost_budget, overlap_penalty=rho)


def _cost_of(sel: List[str], costs: Dict[str, float]) -> float:
    return sum(costs[v] for v in sel)


def run_constrained_greedy(topo, paths, cost_budget: float, overlap_penalty: float = 0.0) -> Dict[str, Any]:
    """Best of (a) plain marginal-gain greedy and (b) marginal-gain-per-cost greedy.

    Stops when no feasible node improves fitness.
    """
    costs = {str(n["id"]): float(n.get("cost", 1.0)) for n in topo["nodes"]}
    best: Optional[Dict[str, Any]] = None
    for variant in ("gain", "ratio"):
        sel: List[str] = []
        cur = 0.0
        while True:
            pick, pick_key, pick_fit = None, 0.0, cur
            for nid, c in costs.items():
                if nid in sel or _cost_of(sel, costs) + c > cost_budget + EPS:
                    continue
                f = _fit(sel + [nid], topo, paths, cost_budget, overlap_penalty)
                gain = f - cur
                if gain <= EPS:
                    continue
                key = gain if variant == "gain" else gain / c
                if key > pick_key + EPS:
                    pick, pick_key, pick_fit = nid, key, f
            if pick is None:
                break
            sel.append(pick)
            cur = pick_fit
        if best is None or cur > best["fitness"]:
            best = {"fitness": round(cur, 6), "placement": list(sel), "variant": variant}
    return best


def run_constrained_degree(topo, paths, cost_budget: float, overlap_penalty: float = 0.0) -> Dict[str, Any]:
    """Takes nodes by descending degree, skipping any that no longer fit the cost budget."""
    costs = {str(n["id"]): float(n.get("cost", 1.0)) for n in topo["nodes"]}
    order = sorted(topo["nodes"], key=lambda n: (-n.get("degree", 0), str(n["id"])))
    sel: List[str] = []
    for n in order:
        nid = str(n["id"])
        if _cost_of(sel, costs) + costs[nid] <= cost_budget + EPS:
            sel.append(nid)
    return {"fitness": round(_fit(sel, topo, paths, cost_budget, overlap_penalty), 6), "placement": sel}


def run_constrained_random(
    topo, paths, cost_budget: float, overlap_penalty: float = 0.0, num_trials: int = 100, seed: int = 42
) -> Dict[str, Any]:
    """Mean fitness of random maximal feasible placements."""
    rng = random.Random(seed)
    costs = {str(n["id"]): float(n.get("cost", 1.0)) for n in topo["nodes"]}
    ids = list(costs)
    scores = []
    for _ in range(num_trials):
        rng.shuffle(ids)
        sel: List[str] = []
        for nid in ids:
            if _cost_of(sel, costs) + costs[nid] <= cost_budget + EPS:
                sel.append(nid)
        scores.append(_fit(sel, topo, paths, cost_budget, overlap_penalty))
    return {
        "mean_fitness": round(float(np.mean(scores)), 6),
        "std_fitness": round(float(np.std(scores)), 6),
        "min_fitness": round(float(np.min(scores)), 6),
        "max_fitness": round(float(np.max(scores)), 6),
    }


def run_constrained_exact(
    topo, paths, cost_budget: float, overlap_penalty: float = 0.0, max_nodes: int = 18
) -> Optional[Dict[str, Any]]:
    """Exhaustive search over feasible subsets (DFS with cost pruning). None if too many nodes."""
    ids = [str(n["id"]) for n in topo["nodes"]]
    if len(ids) > max_nodes:
        return None
    costs = {i: float(n.get("cost", 1.0)) for i, n in zip(ids, topo["nodes"])}
    best = {"fitness": -1.0, "placement": []}

    def dfs(i: int, sel: List[str], spent: float) -> None:
        if i == len(ids):
            f = _fit(sel, topo, paths, cost_budget, overlap_penalty) if sel else 0.0
            if f > best["fitness"]:
                best["fitness"], best["placement"] = f, list(sel)
            return
        dfs(i + 1, sel, spent)
        if spent + costs[ids[i]] <= cost_budget + EPS:
            sel.append(ids[i])
            dfs(i + 1, sel, spent + costs[ids[i]])
            sel.pop()

    dfs(0, [], 0.0)
    return {"fitness": round(best["fitness"], 6), "placement": best["placement"]}


def compare_constrained_strategies(
    topo: Dict[str, Any],
    paths: List[Dict[str, Any]],
    cost_budget: float,
    overlap_penalty: float,
    ga_fitness: float,
    ga_placement: List[str],
    seed: int = 42,
) -> Dict[str, Any]:
    """Same shape as ``baselines.compare_all_strategies`` for the cost-constrained problem."""
    greedy = run_constrained_greedy(topo, paths, cost_budget, overlap_penalty)
    degree = run_constrained_degree(topo, paths, cost_budget, overlap_penalty)
    rand = run_constrained_random(topo, paths, cost_budget, overlap_penalty, seed=seed)
    exact = run_constrained_exact(topo, paths, cost_budget, overlap_penalty)
    return {
        "ga": {"fitness": round(ga_fitness, 6), "placement": ga_placement},
        "random": rand,
        "degree": {"fitness": degree["fitness"], "placement": degree["placement"]},
        "greedy": {"fitness": greedy["fitness"], "placement": greedy["placement"]},
        "exact": {"fitness": exact["fitness"], "placement": exact["placement"]} if exact else None,
    }
