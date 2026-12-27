"""Synthetic network topology generator using NetworkX."""

import logging
import uuid
import random
from typing import Dict, List, Any, Optional
import networkx as nx

logger = logging.getLogger(__name__)


def generate_synthetic_network(
    num_nodes: int = 50,
    graph_type: str = "barabasi_albert",
    seed: int = 42,
    m: int = 2,
    p: float = 0.1,
    k_neighbors: int = 4,
    entry_count: int = 4,
    target_count: int = 3,
    detection_capabilities: Optional[Dict[str, float]] = None,
) -> Dict[str, Any]:
    """Generates a connected synthetic network topology and tags entry/target assets.
    
    Supported graph_type:
    - 'barabasi_albert': Scale-free graph with preferential attachment (realistic hub-and-spoke networks).
    - 'watts_strogatz': Small-world graph with high clustering and short path lengths.
    - 'erdos_renyi': Random graph model.
    """
    local_rng = random.Random(seed)

    if num_nodes < 5:
        raise ValueError("Network must have at least 5 nodes.")

    # 1. Generate graph based on requested type
    if graph_type == "barabasi_albert":
        # m must be < num_nodes
        effective_m = max(1, min(m, num_nodes - 1))
        G = nx.barabasi_albert_graph(n=num_nodes, m=effective_m, seed=seed)
    elif graph_type == "watts_strogatz":
        effective_k = max(2, min(k_neighbors, num_nodes - 1))
        if effective_k % 2 != 0:
            effective_k -= 1
        G = nx.connected_watts_strogatz_graph(n=num_nodes, k=effective_k, p=p, seed=seed)
    elif graph_type == "erdos_renyi":
        G = nx.erdos_renyi_graph(n=num_nodes, p=max(0.1, p), seed=seed)
    else:
        raise ValueError(f"Unsupported graph type: '{graph_type}'. Use barabasi_albert, watts_strogatz, or erdos_renyi.")

    # 2. Ensure graph is fully connected
    if not nx.is_connected(G):
        # Connect isolated components by adding bridging edges
        components = list(nx.connected_components(G))
        for i in range(len(components) - 1):
            u = local_rng.choice(list(components[i]))
            v = local_rng.choice(list(components[i + 1]))
            G.add_edge(u, v)

    # 3. Compute centralities and node properties
    degree_dict = dict(G.degree())
    sorted_by_degree = sorted(degree_dict.items(), key=lambda item: item[1])

    # Entry nodes: Low degree nodes on network perimeter (external facing)
    entry_count = min(entry_count, max(1, num_nodes // 5))
    target_count = min(target_count, max(1, num_nodes // 10))

    entry_candidates = [str(node) for node, deg in sorted_by_degree[:entry_count * 2]]
    entry_rng = random.Random(seed)
    entry_nodes = entry_rng.sample(entry_candidates, min(entry_count, len(entry_candidates)))

    # Target nodes: High degree nodes (critical assets, databases, domain controllers)
    target_candidates = [
        str(node) for node, deg in reversed(sorted_by_degree)
        if str(node) not in entry_nodes
    ]
    target_nodes = target_candidates[:target_count]

    # 4. Assign detection capabilities (d_v in [0, 1])
    # Fetch empirical d_v from held-out CICIDS2017 test attack flows via trained ML model
    all_node_ids = [str(node) for node in G.nodes()]
    if detection_capabilities is None:
        try:
            from app.core.data_loader import node_detection_estimator
            detection_capabilities = node_detection_estimator.compute_node_detection_capabilities(
                node_ids=all_node_ids,
                seed=seed,
            )
        except Exception as exc:
            logger.warning("Falling back to synthetic d_v values (ML estimator unavailable): %s", exc)
            detection_capabilities = None

    rng = random.Random(seed)
    nodes_data: List[Dict[str, Any]] = []
    for node in G.nodes():
        node_id = str(node)
        role = "normal"
        if node_id in entry_nodes:
            role = "entry"
        elif node_id in target_nodes:
            role = "target"

        if detection_capabilities and node_id in detection_capabilities:
            d_v = float(detection_capabilities[node_id])
        else:
            # Deterministic baseline capability between 0.65 and 0.95
            d_v = round(rng.uniform(0.65, 0.95), 4)

        nodes_data.append({
            "id": node_id,
            "label": f"Host-{node_id}",
            "degree": degree_dict[node],
            "role": role,
            "d_v": d_v,
        })

    edges_data: List[Dict[str, Any]] = []
    for u, v in G.edges():
        edges_data.append({
            "source": str(u),
            "target": str(v),
            "weight": 1.0,
        })

    topo_id = str(uuid.uuid4())
    return {
        "id": topo_id,
        "name": f"{graph_type.replace('_', ' ').title()} Network ({num_nodes} nodes)",
        "num_nodes": len(nodes_data),
        "num_edges": len(edges_data),
        "graph_type": graph_type,
        "nodes": nodes_data,
        "edges": edges_data,
        "entry_nodes": entry_nodes,
        "target_nodes": target_nodes,
    }


def to_networkx_graph(topology_data: Dict[str, Any]) -> nx.Graph:
    """Reconstructs a NetworkX Graph from serialized topology data."""
    G = nx.Graph()
    for n in topology_data["nodes"]:
        G.add_node(str(n["id"]), **n)
    for e in topology_data["edges"]:
        G.add_edge(str(e["source"]), str(e["target"]), weight=e.get("weight", 1.0))
    return G
