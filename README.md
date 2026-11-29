# Real-Time Hotel Room Pricing using Operations Research

A hotel has a fixed number of rooms and a booking window. Each day it must choose a price,
knowing the competitor's price and how many rooms are left. We compare two Operations Research
techniques against a simple rule-based baseline:

1. **Dynamic Programming** (`dp_pricing.py`): plans ahead using days left and rooms left.
2. **Linear / Nonlinear Optimization** (`lp_pricing.py`): maximizes today's revenue under capacity limits.
3. **Baseline** (`baseline_pricing.py`): follow the competitor, +10% if occupancy > 80%, -10% if < 50%.

## Results (1000 simulated seasons, same seeds for every method)

| Method | Mean revenue (INR) | Uplift vs baseline | Occupancy | RevPAR | ADR |
|---|---|---|---|---|---|
| Baseline | 335,486 | 0.0% | 99.7% | 3,355 | 3,366 |
| LP | 363,443 | +8.3% | 96.1% | 3,634 | 3,784 |
| DP | 369,295 | +10.1% | 97.9% | 3,693 | 3,771 |

Charts are in `report/figures/`. Full write-up: `report/report.md`.

## Project structure

```
config.py            shared parameters (P1)
data_generator.py    demand model and synthetic data (P1)
simulation.py        season simulator (P1)
dp_pricing.py        Dynamic Programming pricing (P2)
lp_pricing.py        LP / NLP pricing (P3)
baseline_pricing.py  rule-based benchmark (P4)
metrics.py           revenue, occupancy, RevPAR, ADR, price gap (P4)
visualize.py         charts (P4)
run_comparison.py    runs all methods, saves table and charts (P4)
compare.ipynb        final comparison notebook (P4)
notebooks/           DP and LP demo notebooks (P2, P3)
report/              report, comparison table, figures (P4)
```

## Team and file ownership

| Person | Role | Files | Branch |
|---|---|---|---|
| P1 | Data + Simulation | `config.py`, `data_generator.py`, `simulation.py`, `data/` | `feature/data-sim` |
| P2 | Dynamic Programming | `dp_pricing.py`, `notebooks/dp_demo.ipynb` | `feature/dp` |
| P3 | LP / NLP | `lp_pricing.py`, `notebooks/lp_demo.ipynb` | `feature/lp` |
| P4 | Baselines, metrics, viz, report | `baseline_pricing.py`, `metrics.py`, `visualize.py`, `run_comparison.py`, `compare.ipynb`, `README.md`, `requirements.txt`, `report/` | `feature/analysis-report` |

## Shared function signatures

```python
get_dp_price(days_left, rooms_left, comp_price, params) -> float
get_lp_price(occupancy, comp_price, params) -> float
get_baseline_price(occupancy, comp_price, params) -> float
```

## Run

Run everything from the repo root.

```bash
pip install -r requirements.txt
python run_comparison.py      # table + charts into report/
jupyter notebook compare.ipynb
```

## Metrics

- **Revenue**: total income per season (INR).
- **Occupancy**: share of rooms sold.
- **RevPAR**: revenue per available room = revenue / total rooms.
- **ADR**: average daily rate = revenue / rooms sold.
- **Price gap**: our average price minus the competitor's, in %.

## Workflow

Make your own branch, edit only your own files, run `git pull origin main`, then open a PR.
Merge order: P1 -> P2 -> P3 -> P4.
