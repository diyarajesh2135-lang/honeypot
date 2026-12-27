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

## Known limitations
See [ROADMAP.md](ROADMAP.md).
