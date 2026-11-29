"""Run Baseline vs LP vs DP and save the table and all charts (owner: P4).

    python run_comparison.py

Outputs:
    report/comparison_table.csv
    report/figures/*.png
"""
import os

import matplotlib

matplotlib.use("Agg")  # script mode: save PNGs, no window needed

from baseline_pricing import get_baseline_price
from config import PARAMS
from dp_pricing import get_dp_price
from lp_pricing import get_lp_price
from metrics import average_price_gap, compare_methods, track_many
from simulation import run_simulation
from visualize import (plot_occupancy_vs_time, plot_price_gap, plot_price_vs_time,
                       plot_revenue_comparison, plot_revenue_distribution)

# name -> (pricing function, mode). mode "dp" = DP signature, "occ" = occupancy signature.
METHODS = {
    "Baseline": (get_baseline_price, "occ"),
    "LP": (get_lp_price, "occ"),
    "DP": (get_dp_price, "dp"),
}

OUT_DIR = "report"
FIG_DIR = os.path.join(OUT_DIR, "figures")


def main(n_tracked=200):
    os.makedirs(FIG_DIR, exist_ok=True)

    results = {n: run_simulation(f, m, PARAMS) for n, (f, m) in METHODS.items()}
    episodes = {n: track_many(f, m, PARAMS, n=n_tracked) for n, (f, m) in METHODS.items()}

    table = compare_methods(results, PARAMS)
    table["price_gap_pct"] = {n: round(average_price_gap(e)[1], 2) for n, e in episodes.items()}
    table.to_csv(os.path.join(OUT_DIR, "comparison_table.csv"))
    print(table.to_string())

    plot_price_vs_time(episodes, os.path.join(FIG_DIR, "price_vs_time.png"))
    plot_occupancy_vs_time(episodes, os.path.join(FIG_DIR, "occupancy_vs_time.png"))
    plot_revenue_comparison(results, os.path.join(FIG_DIR, "revenue_comparison.png"))
    plot_revenue_distribution(results, os.path.join(FIG_DIR, "revenue_distribution.png"))
    plot_price_gap(episodes, os.path.join(FIG_DIR, "price_gap.png"))
    print(f"\nSaved table and charts in {OUT_DIR}/")


if __name__ == "__main__":
    main()
