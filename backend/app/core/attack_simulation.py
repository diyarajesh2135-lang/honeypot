"""Attack path simulation module for lateral movement in network topologies."""

import random
from typing import Dict, List, Any
import networkx as nx
from app.core.network_topology import to_networkx_graph


def simulate_attack_paths(
    topology_data: Dict[str, Any],
    num_paths: int = 12,
    seed: int = 42,
) -> List[Dict[str, Any]]:
    """Simulates realistic attacker lateral-movement paths from entry points to high-value targets.
    
    Generates shortest paths and alternative exploration walks across the network graph.
    Computes normalized weights w_p (sum(w_p) == 1.0) inversely proportional to path length.
    """
    G = to_networkx_graph(topology_data)
    entry_nodes = [str(x) for x in topology_data.get("entry_nodes", [])]
    target_nodes = [str(x) for x in topology_data.get("target_nodes", [])]

    # Fallbacks if entry/targets not defined
    if not entry_nodes or not target_nodes:
        degree_sorted = sorted(G.degree(), key=lambda x: x[1])
        entry_nodes = [str(degree_sorted[0][0])]
        target_nodes = [str(degree_sorted[-1][0])]

    rng = random.Random(seed)
    raw_paths: List[List[str]] = []

    # 1. Collect all pairwise shortest paths
    for entry in entry_nodes:
        for target in target_nodes:
            if nx.has_path(G, entry, target):
                try:
                    sp = nx.shortest_path(G, source=entry, target=target)
                    raw_paths.append(sp)
                except nx.NetworkXNoPath:
                    continue

    # 2. If additional paths are needed, generate all simple paths up to cutoff or biased random walks
    if len(raw_paths) < num_paths:
        pairs = [(e, t) for e in entry_nodes for t in target_nodes if nx.has_path(G, e, t)]
        rng.shuffle(pairs)
        for e, t in pairs:
            if len(raw_paths) >= num_paths:
                break
            try:
                # k-shortest paths or simple paths with cutoff
                cutoff = min(len(G.nodes()), 8)
                all_simple = list(nx.all_simple_paths(G, source=e, target=t, cutoff=cutoff))
                for p in all_simple:
                    if p not in raw_paths:
                        raw_paths.append(p)
                        if len(raw_paths) >= num_paths:
                            break
            except Exception:
                pass

    # Fallback if still under count: replicate existing paths or simple walks
    if not raw_paths:
        raise ValueError("No viable attack paths could be found in the network graph.")

    # Trim to num_paths
    selected_paths = raw_paths[:num_paths]

    # 3. Calculate path weights: shorter paths are preferred by attackers (w_p proportional to 1 / length)
    # length in edges = len(nodes) - 1
    raw_weights = [1.0 / max(1, len(p) - 1) for p in selected_paths]
    total_raw_weight = sum(raw_weights)
    normalized_weights = [rw / total_raw_weight for rw in raw_weights]

    # Verify normalization within float precision
    sum_w = sum(normalized_weights)
    if abs(sum_w - 1.0) > 1e-9:
        normalized_weights[-1] += (1.0 - sum_w)

    result_paths: List[Dict[str, Any]] = []
    for idx, (path_nodes, weight) in enumerate(zip(selected_paths, normalized_weights)):
        result_paths.append({
            "path_id": idx + 1,
            "nodes": [str(n) for n in path_nodes],
            "entry_node": str(path_nodes[0]),
            "target_node": str(path_nodes[-1]),
            "length": len(path_nodes) - 1,
            "weight": round(weight, 6),
        })

    return result_paths
