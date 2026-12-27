"""Fitness function for honeypot placement optimization."""

from typing import Dict, List, Any, Optional, Sequence, Union


def compute_path_detection_probability(
    path_nodes: Sequence[str],
    placement_map: Dict[str, int],
    detection_capabilities: Dict[str, float],
) -> float:
    """Computes detection probability along a single attack path:
    
    P_detect(p) = 1 - Prod_{v in p} (1 - x_v * d_v)
    """
    miss_prob_product = 1.0
    for node_id in path_nodes:
        x_v = placement_map.get(str(node_id), 0)
        d_v = detection_capabilities.get(str(node_id), 0.0)
        miss_prob_product *= (1.0 - (x_v * d_v))

    return 1.0 - miss_prob_product


def evaluate_placement_fitness(
    placement: Union[Sequence[int], Dict[str, int], Sequence[str]],
    topology_data: Dict[str, Any],
    attack_paths: List[Dict[str, Any]],
    budget: int,
    cost_budget: Optional[float] = None,
    overlap_penalty: float = 0.0,
) -> float:
    """Evaluates the fitness of a candidate honeypot placement.
    
    Fitness(x) = Sum_p (w_p * P_detect(p))
    subject to Sum(x_v) <= budget

    Optional constrained mode (defaults reproduce the original behaviour):
    - cost_budget: replaces the count limit with Sum(cost_v * x_v) <= cost_budget,
      where cost_v is node["cost"] (default 1.0).
    - overlap_penalty (rho in [0, 1]): clustered honeypots weaken each other, e.g. a
      compromised neighbour reveals the fingerprint. For an active node v:
      d_eff(v) = d_v * (1 - rho * (active neighbours of v / degree of v)).
      This makes the objective non-monotone and non-submodular, so greedy loses its guarantee.
    
    Accepts placement either as:
    - Binary list/tuple of length num_nodes [0, 1, 0, ...]
    - Dict of {node_id: 0 or 1}
    - List of selected honeypot node IDs ["2", "7", ...]
    """
    nodes = topology_data["nodes"]
    node_ids = [str(n["id"]) for n in nodes]
    num_nodes = len(node_ids)

    # 1. Convert input placement to node_id -> binary map
    placement_map: Dict[str, int] = {}
    if isinstance(placement, dict):
        placement_map = {str(k): int(v) for k, v in placement.items()}
    elif isinstance(placement, (list, tuple)):
        if len(placement) == num_nodes and all(isinstance(v, (int, bool)) for v in placement):
            # Binary chromosome corresponding to node_ids index
            placement_map = {node_ids[i]: 1 if placement[i] else 0 for i in range(num_nodes)}
        else:
            # List of active honeypot IDs
            active_set = {str(item) for item in placement}
            placement_map = {nid: 1 if nid in active_set else 0 for nid in node_ids}

    # 2. Check budget constraint
    if cost_budget is None:
        active_count = sum(placement_map.values())
        if active_count > budget:
            # Severe penalty for violating the hard budget constraint
            return 0.0
    else:
        total_cost = sum(
            float(n.get("cost", 1.0)) for n in nodes if placement_map.get(str(n["id"]), 0)
        )
        if total_cost > cost_budget + 1e-9:
            return 0.0

    # 3. Retrieve detection capabilities d_v
    detection_capabilities: Dict[str, float] = {
        str(n["id"]): float(n.get("d_v", 0.75)) for n in nodes
    }

    if overlap_penalty > 0.0:
        neighbours: Dict[str, set] = {nid: set() for nid in node_ids}
        for e in topology_data.get("edges", []):
            u, v = str(e["source"]), str(e["target"])
            if u in neighbours and v in neighbours:
                neighbours[u].add(v)
                neighbours[v].add(u)
        for nid in node_ids:
            if placement_map.get(nid, 0) and neighbours[nid]:
                active_nb = sum(placement_map.get(m, 0) for m in neighbours[nid])
                frac = active_nb / len(neighbours[nid])
                detection_capabilities[nid] *= (1.0 - overlap_penalty * frac)

    # 4. Compute weighted expected detection probability across all paths
    total_fitness = 0.0
    for path in attack_paths:
        w_p = float(path.get("weight", 0.0))
        p_detect = compute_path_detection_probability(
            path_nodes=[str(n) for n in path["nodes"]],
            placement_map=placement_map,
            detection_capabilities=detection_capabilities,
        )
        total_fitness += (w_p * p_detect)

    return round(float(total_fitness), 6)
