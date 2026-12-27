# Roadmap / known gaps

- ~~`d_v` near-constant~~ fixed: per-attack-type profiles give a real spread (see README).
- Constrained mode (costs + overlap) is implemented; GA still only ties greedy at best. Next: tune/hybridise the GA (swap local search, adaptive mutation, more generations) and try harder instances (more paths, larger graphs).
- Expose constrained mode and the new baselines in the REST API and UI.
- Attacker adaptation (rerouting around fingerprinted honeypots) is not modelled yet; the overlap penalty is only a proxy.
- ~~Stronger baselines and multi-seed statistics~~ done (see `scripts/run_evaluation.py`). Finding below: the objective saturates, so GA is statistically tied with greedy.
- Evaluate the IDS with leave-one-attack-type-out / day-based splits (CICIDS2017 leakage risk).
- Richer attacker model than 12 shortest-path-weighted paths.
- Run training and optimisation as background jobs.
- Stop `fitness` silently returning 0.0 on over-budget placements; raise instead.
- Replace pickle with a safer model format; add Alembic migrations and pagination.
