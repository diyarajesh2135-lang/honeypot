"""Integration tests for all FastAPI REST API endpoints."""

import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.db.session import init_db

# Initialize database
init_db()


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c


def test_health_endpoint(client):
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"


def test_ids_model_status_endpoint(client):
    response = client.get("/api/ids-model/status")
    assert response.status_code == 200
    data = response.json()
    assert "trained" in data
    assert data["trained"] is True
    assert "metrics" in data
    assert data["metrics"]["accuracy"] > 0.90


def test_topology_generate_and_get(client):
    # 1. Generate topology
    gen_res = client.post(
        "/api/topology/generate",
        json={"num_nodes": 20, "seed": 42, "graph_type": "barabasi_albert", "m": 2},
    )
    assert gen_res.status_code == 201
    topo = gen_res.json()
    assert topo["num_nodes"] == 20
    assert len(topo["nodes"]) == 20
    topo_id = topo["id"]

    # 2. Retrieve topology
    get_res = client.get(f"/api/topology/{topo_id}")
    assert get_res.status_code == 200
    retrieved = get_res.json()
    assert retrieved["id"] == topo_id
    assert retrieved["num_nodes"] == 20

    # 3. 404 for invalid ID
    not_found = client.get("/api/topology/non_existent_id_123")
    assert not_found.status_code == 404


def test_attack_simulation_endpoint(client):
    # Generate a topology first
    gen_res = client.post(
        "/api/topology/generate",
        json={"num_nodes": 15, "seed": 42, "graph_type": "barabasi_albert", "m": 2},
    )
    topo_id = gen_res.json()["id"]

    # Request attack simulation
    sim_res = client.get(f"/api/attack-simulation/{topo_id}?num_paths=6")
    assert sim_res.status_code == 200
    sim_data = sim_res.json()
    assert sim_data["topology_id"] == topo_id
    assert len(sim_data["paths"]) == 6


def test_optimize_and_experiments_flow(client):
    # Generate topology
    gen_res = client.post(
        "/api/topology/generate",
        json={"num_nodes": 20, "seed": 42, "graph_type": "barabasi_albert", "m": 2},
    )
    topo_id = gen_res.json()["id"]

    # 1. Error case: budget > num_nodes
    err_res = client.post(
        "/api/optimize",
        json={"topology_id": topo_id, "budget": 25, "population_size": 20, "generations": 10},
    )
    assert err_res.status_code == 400

    # 2. Valid GA optimization run
    opt_res = client.post(
        "/api/optimize",
        json={
            "topology_id": topo_id,
            "budget": 3,
            "population_size": 25,
            "generations": 15,
            "mutation_rate": 0.05,
            "crossover_rate": 0.8,
            "seed": 42,
        },
    )
    assert opt_res.status_code == 200
    opt_data = opt_res.json()
    assert opt_data["algorithm"] == "GA"
    assert opt_data["budget"] == 3
    assert len(opt_data["best_placement"]) == 3
    assert len(opt_data["fitness_history"]) == 15
    assert "baseline_comparison" in opt_data
    exp_id = opt_data["experiment_id"]

    # 3. List experiments
    list_res = client.get("/api/experiments")
    assert list_res.status_code == 200
    exps = list_res.json()
    assert any(e["id"] == exp_id for e in exps)

    # 4. Get specific experiment
    detail_res = client.get(f"/api/experiments/{exp_id}")
    assert detail_res.status_code == 200
    detail = detail_res.json()
    assert detail["id"] == exp_id
    assert detail["budget"] == 3


def test_baselines_endpoint(client):
    # Generate topology
    gen_res = client.post(
        "/api/topology/generate",
        json={"num_nodes": 18, "seed": 42, "graph_type": "barabasi_albert", "m": 2},
    )
    topo_id = gen_res.json()["id"]

    res = client.post(
        "/api/baselines/run",
        json={"topology_id": topo_id, "budget": 3, "method": "all", "num_trials": 20},
    )
    assert res.status_code == 200
    data = res.json()
    assert "random" in data["results"]
    assert "degree" in data["results"]


def test_optimize_constrained_mode_and_options(client):
    topo_id = client.post(
        "/api/topology/generate",
        json={"num_nodes": 16, "seed": 7, "graph_type": "barabasi_albert", "m": 2},
    ).json()["id"]

    res = client.post(
        "/api/optimize",
        json={
            "topology_id": topo_id,
            "population_size": 20,
            "generations": 8,
            "seed": 7,
            "cost_budget": 8,
            "overlap_penalty": 0.6,
            "local_search": True,
            "seed_with_greedy": True,
        },
    )
    assert res.status_code == 200
    data = res.json()
    costs = data["node_costs"]
    assert sum(costs[n] for n in data["best_placement"]) <= 8
    assert data["budget"] == len(data["best_placement"])
    cmp = data["baseline_comparison"]
    assert {"ga", "random", "degree", "greedy"} <= set(cmp)
    # greedy-seeded GA can never be worse than greedy
    assert data["best_fitness"] >= cmp["greedy"]["fitness"] - 1e-6
    assert data["parameters"]["cost_budget"] == 8

    too_small = client.post("/api/optimize", json={"topology_id": topo_id, "cost_budget": 1, "generations": 5})
    assert too_small.status_code in (200, 400)  # 1 is allowed only if a cost-1 node exists

    # plain count mode now also reports the stronger baselines
    plain = client.post(
        "/api/optimize",
        json={"topology_id": topo_id, "budget": 3, "population_size": 20, "generations": 8},
    ).json()
    assert {"greedy", "betweenness", "exact"} <= set(plain["baseline_comparison"])
    assert plain["node_costs"] is None


def test_baselines_endpoint_new_methods(client):
    topo_id = client.post(
        "/api/topology/generate",
        json={"num_nodes": 14, "seed": 3, "graph_type": "barabasi_albert", "m": 2},
    ).json()["id"]
    res = client.post("/api/baselines/run", json={"topology_id": topo_id, "budget": 3, "method": "all", "num_trials": 20})
    assert res.status_code == 200
    results = res.json()["results"]
    assert {"random", "degree", "betweenness", "greedy", "exact"} <= set(results)
    assert results["exact"]["fitness"] >= results["greedy"]["fitness"] - 1e-9
