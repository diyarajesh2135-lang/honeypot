# Roadmap / known gaps

- `d_v` is near-constant across nodes (mean classifier probability ~0.99), so placement is driven by graph structure; make it heterogeneous.
- ~~Stronger baselines and multi-seed statistics~~ done (see `scripts/run_evaluation.py`). Finding below: the objective saturates, so GA is statistically tied with greedy.
- Make the problem harder so methods separate: lower/heterogeneous `d_v`, more attack paths, larger graphs, smaller budgets.
- Evaluate the IDS with leave-one-attack-type-out / day-based splits (CICIDS2017 leakage risk).
- Richer attacker model than 12 shortest-path-weighted paths.
- Run training and optimisation as background jobs.
- Stop `fitness` silently returning 0.0 on over-budget placements; raise instead.
- Replace pickle with a safer model format; add Alembic migrations and pagination.
