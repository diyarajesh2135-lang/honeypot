# Optimal Honeypot Placement

Genetic-algorithm optimisation of honeypot placement on a synthetic network, with an
IDS classifier (RandomForest on CICIDS2017 flow features) supplying per-node detection
capability `d_v`. FastAPI backend, React + Cytoscape frontend.

Fitness: `sum_p w_p * (1 - prod_{v in p}(1 - x_v * d_v))` subject to `sum(x_v) == budget`.

## Quick start

### Docker
```bash
docker compose up --build
# frontend: http://localhost:5173   API docs: http://localhost:8000/docs
```

### Local
```bash
# backend
cd backend
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload

# frontend (new terminal)
cd frontend
npm ci && npm run dev
```

### Tests
```bash
cd backend && python -m pytest -q
cd frontend && npm run lint && npm run build
```

## Retraining the IDS model
`backend/models/ids_model.pkl` was produced with scikit-learn 1.8.0, which is pinned in
`requirements.txt`. To rebuild from scratch:
```bash
cd backend
python scripts/download_dataset.py
python scripts/preprocess_data.py
python scripts/train_model.py
```
Note: processed features are standard-scaled. `IDSClassifier.predict_attack_probability`
expects scaled input by default; pass `already_scaled=False` for raw flow features.

## Evaluating GA against baselines
```bash
cd backend
python -m scripts.run_evaluation --seeds 20 --nodes 50 --budget 5 --out results.json
```
One fresh topology per seed; reports mean, 95% t-interval, and paired Wilcoxon tests of GA vs
greedy, betweenness, degree, random (and `--exact` brute force on small graphs).

Node detection capability `d_v` is now heterogeneous: each node is exposed to a seeded profile of 1-3
CICIDS2017 attack types (chosen uniformly over types), and `d_v` is the IDS's mean attack probability on
real held-out flows of those types. Hard types (Infiltration ~0.49, SQL injection ~0.65, Bot ~0.82) pull
`d_v` down; easy ones (DDoS, FTP-Patator) are ~1.0. `mode="uniform"` restores the old near-constant behaviour.

Results, 20 seeds each, mean fitness (higher is better):

| setting | GA | greedy | degree | betweenness | random | exact |
|---|---|---|---|---|---|---|
| 50 nodes, budget 5 | 0.976 | 0.974 | 0.919 | 0.906 | 0.234 | - |
| 100 nodes, budget 2 | 0.800 | 0.799 | 0.758 | 0.729 | 0.053 | - |
| 20 nodes, budget 3 | 0.943 | 0.942 | 0.922 | 0.919 | 0.357 | 0.943 |

- GA beats degree, betweenness and random (Wilcoxon p < 0.01 in every setting).
- GA matches the brute-force optimum on all 20 small instances.
- GA is statistically tied with greedy (p = 0.18-0.78): greedy is within ~0.2% of GA. The objective is
  monotone submodular, so greedy is near-optimal; the GA's advantage here is its flexibility (it could
  handle non-submodular costs or constraints), not accuracy on this objective.

## Constrained mode: node costs and honeypot overlap
Opt-in (the REST API and UI still use the plain count budget). Each node gets a deployment cost 1-5
(higher for hubs), the budget becomes a total cost, and an overlap penalty `rho` weakens honeypots
that sit next to each other: `d_eff(v) = d_v * (1 - rho * active_neighbours / degree)`. This makes the
objective non-monotone and non-submodular, so greedy loses its (1 - 1/e) guarantee.
```bash
python -m scripts.run_evaluation --seeds 15 --nodes 50 --cost-budget 10 --overlap 0.5
python -m scripts.run_evaluation --seeds 12 --nodes 16 --cost-budget 8 --overlap 0.9 --exact
```
The GA can also be seeded with a greedy solution (`initial_placements=`), which with elitism means it
never ends worse than greedy.

| setting (mean fitness) | GA | GA seeded with greedy | greedy | degree | random | exact |
|---|---|---|---|---|---|---|
| 50 nodes, cost 10, rho 0.5 (20 seeds) | 0.944 | - | 0.944 | 0.740 | 0.246 | - |
| 16 nodes, cost 8, rho 0.9 (12 seeds) | 0.967 | - | 0.967 | 0.815 | 0.563 | 0.967 |
| 100 nodes Watts-Strogatz, 40 paths, cost 12, rho 0.9 (15 seeds) | 0.970 | 0.981 | 0.979 | 0.456 | 0.254 | - |

Honest reading: on small and medium instances GA = greedy = optimum. On the largest instance the plain
GA is significantly **worse** than greedy (p = 0.003: it under-searches 100 nodes in 80 generations).
Two fixes, 10 seeds on that instance (mean fitness): plain GA 0.970, GA with swap local search 0.977
(beats plain GA on 8/10 seeds, p = 0.008, and is now statistically tied with greedy 0.980, p = 0.58),
greedy-seeded GA 0.983 (best; beats plain GA 10/10). So a GA pays off here as a refinement on top of a
good constructive heuristic; a decisive edge over greedy still needs harder instances.

## API and UI
`POST /api/optimize` accepts optional `cost_budget`, `overlap_penalty`, `local_search`, `seed_with_greedy`
(when `cost_budget` is set it replaces `budget`; the response then includes `node_costs`). Every run now
returns `greedy`, `betweenness` and (small graphs) `exact` baselines in `baseline_comparison`, and
`POST /api/baselines/run` supports them too. The UI has an "Advanced options" panel and the comparison
chart shows the extra baselines.

## Known limitations
See [ROADMAP.md](ROADMAP.md).
