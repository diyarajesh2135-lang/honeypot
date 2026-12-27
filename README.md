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

## Known limitations
See [ROADMAP.md](ROADMAP.md).
