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

Result on 20 seeds, 50-node Barabasi-Albert, budget 5 (fitness, higher is better):

| method | mean | 95% CI |
|---|---|---|
| GA | 0.9957 | 0.9946-0.9969 |
| greedy | 0.9956 | 0.9944-0.9968 |
| degree | 0.9894 | 0.9870-0.9918 |
| betweenness | 0.9715 | 0.9332-1.0098 (t-interval, exceeds 1 because of skew) |
| random | 0.2551 | 0.2399-0.2702 |

GA beats degree, betweenness and random on every seed (p < 1e-5) but is statistically tied
with greedy (p = 0.96): the objective saturates near 1.0 because `d_v` is about 0.99 on every
node. See the roadmap.

## Known limitations
See [ROADMAP.md](ROADMAP.md).
