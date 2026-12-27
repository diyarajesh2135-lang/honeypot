"""Unit tests for the multi-seed evaluation helpers."""

from app.core.evaluation import mean_ci, paired_wilcoxon, run_multi_seed_evaluation


def test_mean_ci_contains_mean():
    r = mean_ci([0.5, 0.6, 0.55, 0.62, 0.58])
    assert r["ci_low"] < r["mean"] < r["ci_high"]
    assert r["n"] == 5


def test_mean_ci_single_value():
    r = mean_ci([0.4])
    assert r["ci_low"] == r["ci_high"] == 0.4


def test_wilcoxon_identical_returns_none():
    assert paired_wilcoxon([0.1, 0.2, 0.3], [0.1, 0.2, 0.3]) is None


def test_wilcoxon_detects_consistent_gain():
    a = [0.9 + 0.001 * i for i in range(12)]
    b = [0.5 + 0.001 * i for i in range(12)]
    assert paired_wilcoxon(a, b) < 0.01


def test_multi_seed_evaluation_structure_and_determinism():
    kwargs = dict(
        seeds=[0, 1, 2],
        num_nodes=15,
        budget=3,
        ga_params={"generations": 8, "population_size": 12},
        random_trials=20,
        include_exact=True,
    )
    r1 = run_multi_seed_evaluation(**kwargs)
    r2 = run_multi_seed_evaluation(**kwargs)
    assert r1["per_seed"] == r2["per_seed"]
    assert set(r1["summary"]) >= {"ga", "greedy", "betweenness", "degree", "random", "exact"}
    assert len(r1["per_seed"]) == 3
    for row in r1["per_seed"]:
        assert row["exact"] >= row["ga"] - 1e-9
        assert row["exact"] >= row["greedy"] - 1e-9
    v = r1["ga_vs_others"]["random"]
    assert v["ga_wins"] + v["ties"] + v["ga_losses"] == 3
