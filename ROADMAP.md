# Roadmap / known gaps

- `d_v` is near-constant across nodes (mean classifier probability ~0.99), so placement is driven by graph structure; make it heterogeneous.
- Add stronger baselines: greedy marginal gain, betweenness centrality, exact solver on small graphs.
- Report multi-seed means and confidence intervals, with significance tests.
- Evaluate the IDS with leave-one-attack-type-out / day-based splits (CICIDS2017 leakage risk).
- Richer attacker model than 12 shortest-path-weighted paths.
- Run training and optimisation as background jobs.
- Stop `fitness` silently returning 0.0 on over-budget placements; raise instead.
- Replace pickle with a safer model format; add Alembic migrations and pagination.
