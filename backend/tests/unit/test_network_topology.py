"""Unit tests for synthetic network topology generation."""

import networkx as nx
from app.core.network_topology import generate_synthetic_network, to_networkx_graph


def test_barabasi_albert_generation():
    num_nodes = 30
    topo = generate_synthetic_network(num_nodes=num_nodes, graph_type="barabasi_albert", seed=42)

    assert topo["num_nodes"] == num_nodes
    assert len(topo["nodes"]) == num_nodes
    assert topo["num_edges"] == len(topo["edges"])
    assert topo["graph_type"] == "barabasi_albert"

    # Verify graph is connected
    G = to_networkx_graph(topo)
    assert nx.is_connected(G)
    assert len(G.nodes()) == num_nodes

    # Verify entry and target nodes
    assert len(topo["entry_nodes"]) > 0
    assert len(topo["target_nodes"]) > 0
    # Entry and target nodes must be mutually exclusive
    overlap = set(topo["entry_nodes"]).intersection(set(topo["target_nodes"]))
    assert len(overlap) == 0

    # Verify d_v bounds
    for n in topo["nodes"]:
        assert 0.0 <= n["d_v"] <= 1.0


def test_watts_strogatz_generation():
    num_nodes = 20
    topo = generate_synthetic_network(num_nodes=num_nodes, graph_type="watts_strogatz", seed=42)
    assert topo["num_nodes"] == num_nodes
    G = to_networkx_graph(topo)
    assert nx.is_connected(G)


def test_erdos_renyi_generation():
    num_nodes = 25
    topo = generate_synthetic_network(num_nodes=num_nodes, graph_type="erdos_renyi", seed=42)
    assert topo["num_nodes"] == num_nodes
    G = to_networkx_graph(topo)
    assert nx.is_connected(G)
