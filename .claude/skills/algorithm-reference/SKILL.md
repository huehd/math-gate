---
name: algorithm-reference
description: Use when selecting modeling methods and you need quick reference on algorithm categories — optimization, prediction, evaluation, graph, statistics, comprehensive, machine learning. On-demand auxiliary skill, not in the gate pipeline.
---

# Algorithm Reference

Quick-lookup algorithm knowledge base. Read the relevant category file when method-engineer needs reference.

## Quick Matrix

| Problem asks | First try | Backup |
|-------------|-----------|--------|
| "Optimal solution" (linear) | Linear programming | Genetic algorithm if non-linear |
| "Predict future" (few data) | Grey model GM(1,1) | ARIMA if N>30 |
| "Evaluate/rank" | AHP + TOPSIS | Entropy weight method |
| "Explain mechanism" | Differential equations | Cellular automata |
| "Classify" | Random forest | SVM for small data |
| "Shortest path" | Dijkstra | Floyd for all-pairs |

## Category Files

See `references/algorithm-library/`:
- `01-optimization.md` — LP, ILP, GA, PSO, SA, DE
- `02-prediction.md` — Grey, ARIMA, Prophet, LSTM, XGBoost
- `03-evaluation.md` — AHP, TOPSIS, Entropy, DEA
- `04-graph.md` — Dijkstra, Floyd, Max Flow, MST
- `05-statistics.md` — Clustering, PCA, Hypothesis testing
- `06-comprehensive.md` — Monte Carlo, Game theory, ODE/PDE
- `07-machine-learning.md` — RF, SVM, XGBoost, Anomaly detection

## Selection Principle

```
1. Simple method over complex
2. Explainable over black-box
3. Proven on data over elegant on paper
4. Every main model needs a baseline
```
