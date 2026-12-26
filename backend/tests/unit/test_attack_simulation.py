"""Unit tests for attack path simulation."""

import pytest
import networkx as nx
from app.core.network_topology import generate_synthetic_network, to_networkx_graph
from app.core.attack_simulation import simulate_attack_paths


def test_simulate_attack_paths():
    topo = generate_synthetic_network(num_nodes=30, seed=42)
    G = to_networkx_graph(topo)

    num_paths = 10
    paths = simulate_attack_paths(topo, num_paths=num_paths, seed=42)

    assert len(paths) == num_paths

    total_weight = 0.0
    for p in paths:
        nodes = p["nodes"]
        # Must have at least entry and target
        assert len(nodes) >= 2
        assert nodes[0] in topo["entry_nodes"]
        assert nodes[-1] in topo["target_nodes"]

        # Every consecutive pair in path must be an actual edge in the graph
        for i in range(len(nodes) - 1):
            u, v = nodes[i], nodes[i + 1]
            assert G.has_edge(u, v), f"Edge ({u}, {v}) in simulated path does not exist in graph"

        total_weight += p["weight"]

    # Path weights must sum to 1.0 within float precision
    assert total_weight == pytest.approx(1.0, rel=1e-5)
