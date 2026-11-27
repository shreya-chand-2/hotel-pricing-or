# Real-Time Hotel Room Pricing using Operations Research

Two OR techniques adjust room prices based on occupancy and competitor rates:

1. **Dynamic Programming** (`dp_pricing.py`) - P2
2. **Linear / Nonlinear Optimization** (`lp_pricing.py`) - P3

## Team and file ownership

| Person | Role | Files | Branch |
|---|---|---|---|
| P1 | Data + Simulation | `config.py`, `data_generator.py`, `simulation.py`, `data/` | `feature/data-sim` |
| P2 | Dynamic Programming | `dp_pricing.py`, `notebooks/dp_demo.ipynb` | `feature/dp` |
| P3 | LP / NLP | `lp_pricing.py`, `notebooks/lp_demo.ipynb` | `feature/lp` |
| P4 | Baselines, metrics, viz, report | `baseline_pricing.py`, `metrics.py`, `visualize.py`, `compare.ipynb`, `README.md`, `requirements.txt`, `report/` | `feature/analysis-report` |

## Shared function signatures

```python
get_dp_price(days_left, rooms_left, comp_price, params) -> float
get_lp_price(occupancy, comp_price, params) -> float
get_baseline_price(occupancy, comp_price, params) -> float
```

## Workflow

Apni branch banao, sirf apni files edit karo, `git pull origin main` karke PR daalo. Merge order: P1 -> P2 -> P3 -> P4.

## Run

```bash
pip install -r requirements.txt
python lp_pricing.py
```
