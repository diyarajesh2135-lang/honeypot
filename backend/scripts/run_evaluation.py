"""CLI: multi-seed GA-vs-baselines evaluation.

Usage (from backend/):
    python -m scripts.run_evaluation --seeds 30 --nodes 50 --budget 5 --out results.json
"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.core.evaluation import run_constrained_evaluation, run_multi_seed_evaluation  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seeds", type=int, default=20, help="number of seeds (0..N-1)")
    ap.add_argument("--nodes", type=int, default=50)
    ap.add_argument("--graph-type", default="barabasi_albert")
    ap.add_argument("--budget", type=int, default=5)
    ap.add_argument("--generations", type=int, default=50)
    ap.add_argument("--population", type=int, default=50)
    ap.add_argument("--exact", action="store_true", help="also compute brute-force optimum when feasible")
    ap.add_argument("--cost-budget", type=float, default=None,
                    help="enable constrained mode: node costs 1-5, total cost budget instead of count")
    ap.add_argument("--overlap", type=float, default=0.0,
                    help="overlap penalty rho in [0,1] (constrained mode): neighbouring honeypots weaken each other")
    ap.add_argument("--out", type=Path, default=None)
    args = ap.parse_args()

    ga_params = {"generations": args.generations, "population_size": args.population}
    if args.cost_budget is not None:
        result = run_constrained_evaluation(
            seeds=list(range(args.seeds)),
            num_nodes=args.nodes,
            graph_type=args.graph_type,
            cost_budget=args.cost_budget,
            overlap_penalty=args.overlap,
            ga_params=ga_params,
            include_exact=args.exact,
        )
    else:
        result = run_multi_seed_evaluation(
            seeds=list(range(args.seeds)),
            num_nodes=args.nodes,
            graph_type=args.graph_type,
            budget=args.budget,
            ga_params=ga_params,
            include_exact=args.exact,
        )

    print(f"{'method':<12}{'mean':>9}{'95% CI':>24}")
    for m, s in result["summary"].items():
        print(f"{m:<12}{s['mean']:>9.4f}   [{s['ci_low']:.4f}, {s['ci_high']:.4f}]")
    print("\nGA vs others (paired by seed):")
    for m, v in result["ga_vs_others"].items():
        p = "n/a" if v["wilcoxon_p"] is None else f"{v['wilcoxon_p']:.4g}"
        print(f"  vs {m:<12} W/T/L={v['ga_wins']}/{v['ties']}/{v['ga_losses']}  mean diff={v['mean_diff_ga_minus_other']:+.4f}  p={p}")

    if "ga_seeded_vs_others" in result:
        print("\nGA seeded with greedy vs others (paired by seed):")
        for m, v in result["ga_seeded_vs_others"].items():
            p = "n/a" if v["wilcoxon_p"] is None else f"{v['wilcoxon_p']:.4g}"
            print(f"  vs {m:<12} W/T/L={v['ga_wins']}/{v['ties']}/{v['ga_losses']}  mean diff={v['mean_diff_ga_minus_other']:+.4f}  p={p}")

    if args.out:
        args.out.write_text(json.dumps(result, indent=2))
        print(f"\nSaved {args.out}")


if __name__ == "__main__":
    main()
