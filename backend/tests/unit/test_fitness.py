"""Unit tests for the mathematical honeypot fitness function."""

import pytest
from app.core.fitness import (
    compute_path_detection_probability,
    evaluate_placement_fitness,
)


def test_hand_computed_single_path_example():
    """Validates the exact mathematical formula against a hand-computed 3-node graph.
    
    Nodes: 0, 1, 2
    d_0 = 0.8, d_1 = 0.5, d_2 = 0.9
    Path: [0 -> 1 -> 2], weight w_p = 1.0
    
    Case A: Honeypot only on node 1 (x = [0, 1, 0], budget k = 1)
      Product of miss probabilities:
        v=0: (1 - 0 * 0.8) = 1.0
        v=1: (1 - 1 * 0.5) = 0.5
        v=2: (1 - 0 * 0.9) = 1.0
        Product = 1.0 * 0.5 * 1.0 = 0.5
      P_detect(p) = 1 - 0.5 = 0.500000
      Fitness = 1.0 * 0.5 = 0.500000
    """
    path = ["0", "1", "2"]
    placement_map = {"0": 0, "1": 1, "2": 0}
    detection_capabilities = {"0": 0.8, "1": 0.5, "2": 0.9}

    p_detect = compute_path_detection_probability(path, placement_map, detection_capabilities)
    assert p_detect == pytest.approx(0.5, rel=1e-6)

    # Topology dict representation
    topology_data = {
        "nodes": [
            {"id": "0", "d_v": 0.8},
            {"id": "1", "d_v": 0.5},
            {"id": "2", "d_v": 0.9},
        ],
        "edges": [{"source": "0", "target": "1"}, {"source": "1", "target": "2"}],
    }
    attack_paths = [
        {"path_id": 1, "nodes": ["0", "1", "2"], "weight": 1.0}
    ]

    fitness = evaluate_placement_fitness(
        placement=["1"],
        topology_data=topology_data,
        attack_paths=attack_paths,
        budget=1,
    )
    assert fitness == pytest.approx(0.5, rel=1e-5)


def test_hand_computed_multi_path_example():
    """Validates multi-path weighted fitness computation.
    
    Nodes: 0, 1, 2
    d_0 = 0.8, d_1 = 0.5, d_2 = 0.9
    Path 1: [0 -> 1], weight w_1 = 0.6
    Path 2: [1 -> 2], weight w_2 = 0.4
    
    Placement: Honeypots at nodes 0 and 2 (x = [1, 0, 1], budget k = 2)
      Path 1: misses node 0 with prob (1 - 0.8) = 0.2; node 1 has no honeypot (prob 1.0).
              P_detect(p1) = 1 - 0.2 = 0.8.
      Path 2: node 1 has no honeypot (prob 1.0); node 2 has honeypot with d_2 = 0.9.
              miss prob = 1 - 0.9 = 0.1.
              P_detect(p2) = 1 - 0.1 = 0.9.
      
      Expected Fitness = (0.6 * 0.8) + (0.4 * 0.9) = 0.48 + 0.36 = 0.84.
    """
    topology_data = {
        "nodes": [
            {"id": "0", "d_v": 0.8},
            {"id": "1", "d_v": 0.5},
            {"id": "2", "d_v": 0.9},
        ],
        "edges": [],
    }
    attack_paths = [
        {"path_id": 1, "nodes": ["0", "1"], "weight": 0.6},
        {"path_id": 2, "nodes": ["1", "2"], "weight": 0.4},
    ]

    fitness = evaluate_placement_fitness(
        placement=["0", "2"],
        topology_data=topology_data,
        attack_paths=attack_paths,
        budget=2,
    )
    assert fitness == pytest.approx(0.84, rel=1e-5)


def test_budget_constraint_enforcement():
    """Violating the budget constraint must produce zero fitness."""
    topology_data = {
        "nodes": [
            {"id": "0", "d_v": 0.8},
            {"id": "1", "d_v": 0.5},
            {"id": "2", "d_v": 0.9},
        ],
        "edges": [],
    }
    attack_paths = [{"path_id": 1, "nodes": ["0", "1", "2"], "weight": 1.0}]

    # 2 honeypots placed when budget is 1
    fitness = evaluate_placement_fitness(
        placement=["0", "1"],
        topology_data=topology_data,
        attack_paths=attack_paths,
        budget=1,
    )
    assert fitness == 0.0
