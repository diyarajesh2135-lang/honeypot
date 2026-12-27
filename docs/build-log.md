> **Archived build log.** This is the original walkthrough from the first build. It is kept for history only.
> Several details are out of date: `d_v` is no longer near-constant, the evaluation now uses 20 seeds and more baselines,
> and the headline IDS scores come from a random flow-level split, which is optimistic on CICIDS2017 (see ROADMAP.md).
> For current results and instructions, see the [README](../README.md).

# Optimal Honeypot Placement in a Network for Intrusion Detection

A bio-inspired cybersecurity network defense system integrating **Genetic Algorithms (GA)** with a **Random Forest Intrusion Detection Classifier** trained on the genuine **CICIDS2017** benchmark dataset.

---

## 1. System Architecture & Project Overview

The project solves the subset-selection problem of deploying a limited budget $k$ of honeypot decoy systems across a network topology to maximize the expected probability of intercepting lateral movement attacks.

```mermaid
graph TD
    A["CICIDS2017 Dataset (2.8M Flows)"] --> B["Data Preprocessing (188k Clean Flows, 70 Features)"]
    B --> C["Stratified Train/Test Split (80/20)"]
    C --> D["Random Forest Classifier (100 Trees)"]
    D --> E["Trained Model Artifacts (99.76% Acc, 0.9998 ROC-AUC)"]
    
    F["Network Topology Generator (Scale-Free / Small-World)"] --> G["Empirical Detection Estimation: d_v from Held-Out Attack Flows"]
    G --> H["Attacker Lateral Movement Simulator (Perimeter to Target Assets)"]
    
    H --> I["Genetic Algorithm Optimizer (Binary Chromosome, Strict Budget Repair)"]
    I --> J["Exact Detection Probability Fitness Evaluation"]
    
    J --> K["Benchmark Comparison (GA vs 100-Trial Random vs Degree Centrality)"]
    K --> L["Interactive Cytoscape.js Network Graph & React Dashboard"]
```

---

## 2. Real Dataset & Model Performance (No Placeholders)

### Dataset: CICIDS2017
- **Raw Rows Scanned:** 2,830,743 flows across 8 PCAP CSV records.
- **Combined & Cleaned Rows:** 188,194 valid flows (0 Infs, 0 NaNs).
- **Features Extracted:** 70 network flow statistical features (zero-variance columns removed).
- **Split:** Stratified 80% Train (150,555 flows) / 20% Held-Out Test (37,639 flows).
- **Attack Types Represented:** DDoS, PortScan, DoS Hulk, FTP-Patator, SSH-Patator, Botnet, Web Attacks (Brute Force, XSS, SQLi), GoldenEye, Slowloris, Slowhttptest, Infiltration, Heartbleed.

### Random Forest Classifier Performance on Held-Out Test Set (37,639 samples)

| Metric | Score | Detail |
| :--- | :--- | :--- |
| **Accuracy** | **99.76%** | Real evaluated test performance |
| **Precision** | **99.53%** | Very low false positives |
| **Recall** | **99.49%** | High sensitivity across attack vectors |
| **F1-Score** | **99.51%** | Harmonic mean of precision and recall |
| **ROC-AUC** | **0.9998** | High discrimination threshold |

#### Confusion Matrix
- **True Negatives (Benign Classified Correctly):** 28,310
- **False Positives (False Alarms):** 44
- **False Negatives (Missed Attacks):** 47
- **True Positives (Attacks Intercepted):** 9,238

---

## 3. Mathematical Optimization Formulation

### Decision Vector & Budget Constraint
For a network $G = (V, E)$ with $|V| = N$ nodes:
$$x_v \in \{0, 1\} \quad \forall v \in V, \quad \text{subject to } \sum_{v \in V} x_v = k$$

### Path-Weighted Detection Fitness
Given a set of simulated lateral movement paths $\mathcal{P}$, where each path $p$ has weight $w_p \ge 0$ ($\sum w_p = 1$):
$$P_{\text{detect}}(p) = 1 - \prod_{v \in p} \big(1 - x_v \cdot d_v\big)$$
$$\text{Fitness}(x) = \sum_{p \in \mathcal{P}} w_p \cdot P_{\text{detect}}(p)$$

Where $d_v \in [0, 1]$ is the empirical node detection capability derived from evaluating held-out attack samples through the trained Random Forest classifier.

### Strict Budget Repair Operator
To guarantee that the budget constraint $\sum x_v = k$ is strictly preserved during two-point crossover and bit-flip mutation:
1. If $\sum x_v > k$: randomly select excess active bits ($x_v = 1$) and reset them to $0$.
2. If $\sum x_v < k$: randomly select inactive bits ($x_v = 0$) and activate them to $1$.
3. If $\sum x_v = k$: keep unchanged.

---

## 4. Test Verification Summary

The test suite executed with a **100% pass rate (21 passed in 6.48s)**:

- `test_hand_computed_single_path_example`: Validated hand-computed 3-node graph calculation ($P_{\text{detect}} = 0.500000$).
- `test_hand_computed_multi_path_example`: Validated multi-path hand-computed formula (Fitness $= 0.840000$).
- `test_budget_constraint_enforcement`: Confirmed budget violation penalties.
- `test_repair_operator_strict_budget_enforcement`: Tested across 1,000 randomized bitstrings; verified exact budget $k$ is preserved every single time.
- `test_ga_optimizer_run_and_convergence`: Confirmed monotonic convergence over generations.
- `test_ids_classifier_is_trained_and_predicts_valid_probabilities`: Verified inference on real held-out flow vectors.
- `test_simulate_attack_paths`: Verified path validity and weight normalization ($\sum w_p = 1.0$).
- `test_network_topology`: Verified Barabási-Albert, Watts-Strogatz, and Erdős-Rényi generation.
- `test_highest_degree_baseline`: Verified degree centrality sorting.
- `test_random_baseline`: Verified Monte Carlo baseline statistics.
- `test_api_routes`: Full REST API suite covering topology, attack simulation, GA optimization, baselines, and experiment persistence.

---

## 5. Web Application Features

1. **Top Navigation Bar:**
   - Live backend status indicator (`API: Online`).
   - Dataset badge (`CICIDS2017: 188k flows`).
   - IDS Classifier indicator (`IDS RF: 99.76% Acc`).
   - Model retrain button.
2. **Network Topology Generator:**
   - Sliders for node count (10 to 80).
   - Presets for Small (20), Medium (35), and Large (50) networks.
   - Graph models: Scale-Free (Barabási-Albert), Small-World (Watts-Strogatz), Random (Erdős-Rényi).
3. **GA Control Panel:**
   - Budget ($k$) honeypot selector.
   - Hyperparameter inputs: Population size, Generations, Mutation rate, Crossover rate.
   - Lateral movement attack path toggle.
   - Glowing amber "Run GA Optimization" button.
4. **Interactive Cytoscape.js Network Canvas:**
   - Visual distinction: Entry Nodes (Emerald), Target Assets (Violet Diamond), Normal Hosts (Sky Blue), Deployed Honeypots (Glowing Amber Hexagon).
   - Attack vector overlay highlighting traversed edges.
   - Layout switching (Cose force-directed, Circle, Concentric, Grid).
   - Interactive zoom, pan, and Node Inspector modal with real $d_v$ capability breakdown.
5. **Analytics & Comparison Dashboard:**
   - Recharts GA Convergence Curve (Best vs Average Fitness per generation).
   - Benchmark Comparison Bar Chart (Bio-Inspired GA vs 100-Trial Random vs Degree Centrality).
   - Real IDS Performance Metrics card with the 2x2 confusion matrix.
6. **Experiment History & Audit Trail:**
   - Saved runs table in SQLite with timestamp and best fitness score.
   - "View" button to load historical placement back into the interactive Cytoscape canvas.
   - "JSON" export button to download reproducible experiment reports.

---

## 6. How to Run Locally

Both servers are pre-configured and currently active:

- **Frontend Web UI:** [http://127.0.0.1:5173/](http://127.0.0.1:5173/)
- **Backend Swagger API Docs:** [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- **API Health Check:** [http://127.0.0.1:8000/health](http://127.0.0.1:8000/health)

*(To start manually in the future:)*
```bash
# In backend/
uvicorn app.main:app --host 127.0.0.1 --port 8000

# In frontend/
npm run dev -- --host 127.0.0.1 --port 5173
```
