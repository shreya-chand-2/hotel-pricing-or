"""Charts for comparing pricing methods (owner: P4).

All functions take plain dicts keyed by method name, e.g. {"Baseline": ..., "LP": ..., "DP": ...},
so adding or removing a method needs no code change here.

    plot_price_vs_time(episodes_by_method)        average price per day (+ competitor)
    plot_occupancy_vs_time(episodes_by_method)    average occupancy per day
    plot_revenue_comparison(results_by_method)    mean revenue with 95% CI
    plot_revenue_distribution(results_by_method)  spread of revenue across seasons
    plot_price_gap(episodes_by_method)            average price gap to the competitor

Each function returns the matplotlib Figure and, if `save_path` is given, saves it as a PNG.
"""
import matplotlib.pyplot as plt
import numpy as np

from metrics import average_price_gap, daily_average, summarize

COLORS = {"Baseline": "#7f7f7f", "LP": "#1f77b4", "DP": "#d62728"}


def _color(name):
    return COLORS.get(name)  # None -> matplotlib picks a default


def _finish(fig, save_path):
    fig.tight_layout()
    if save_path:
        fig.savefig(save_path, dpi=150, bbox_inches="tight")
    return fig


def plot_price_vs_time(episodes_by_method, save_path=None):
    """Average price charged on each day of the season, with the competitor's average price."""
    fig, ax = plt.subplots(figsize=(9, 4.5))
    for name, episodes in episodes_by_method.items():
        ax.plot(daily_average(episodes, "price"), label=name, color=_color(name), lw=2)
    first = next(iter(episodes_by_method.values()))
    ax.plot(daily_average(first, "comp_price"), label="Competitor", color="black",
            ls="--", lw=1.5)
    ax.set_xlabel("Day of booking window")
    ax.set_ylabel("Average price (INR / night)")
    ax.set_title("Price vs time")
    ax.legend()
    ax.grid(alpha=0.3)
    return _finish(fig, save_path)


def plot_occupancy_vs_time(episodes_by_method, save_path=None):
    """Average share of rooms already sold at the start of each day."""
    fig, ax = plt.subplots(figsize=(9, 4.5))
    for name, episodes in episodes_by_method.items():
        ax.plot(daily_average(episodes, "occupancy") * 100, label=name,
                color=_color(name), lw=2)
    ax.set_xlabel("Day of booking window")
    ax.set_ylabel("Occupancy (%)")
    ax.set_title("Occupancy vs time")
    ax.legend()
    ax.grid(alpha=0.3)
    return _finish(fig, save_path)


def plot_revenue_comparison(results_by_method, save_path=None):
    """Bar chart of mean season revenue; error bars are the 95% confidence interval."""
    names = list(results_by_method)
    stats = [summarize(r) for r in results_by_method.values()]
    means = [s["mean_revenue"] for s in stats]
    cis = [s["ci95"] for s in stats]

    fig, ax = plt.subplots(figsize=(7, 4.5))
    bars = ax.bar(names, means, yerr=cis, capsize=6,
                  color=[_color(n) or "#2ca02c" for n in names])
    for bar, m in zip(bars, means):
        ax.text(bar.get_x() + bar.get_width() / 2, m * 0.5, f"{m:,.0f}",
                ha="center", color="white", fontweight="bold")
    ax.set_ylabel("Mean revenue per season (INR)")
    ax.set_title("Revenue comparison")
    ax.grid(axis="y", alpha=0.3)
    return _finish(fig, save_path)


def plot_revenue_distribution(results_by_method, save_path=None):
    """Boxplot of revenue across all simulated seasons (shows risk, not just the average)."""
    names = list(results_by_method)
    data = [np.asarray(r["revenues"], dtype=float) for r in results_by_method.values()]

    fig, ax = plt.subplots(figsize=(7, 4.5))
    box = ax.boxplot(data, patch_artist=True, showfliers=False)
    ax.set_xticklabels(names)  # works on every matplotlib version
    for patch, n in zip(box["boxes"], names):
        patch.set_facecolor(_color(n) or "#2ca02c")
        patch.set_alpha(0.7)
    ax.set_ylabel("Revenue per season (INR)")
    ax.set_title("Revenue distribution across seasons")
    ax.grid(axis="y", alpha=0.3)
    return _finish(fig, save_path)


def plot_price_gap(episodes_by_method, save_path=None):
    """Average % gap between our price and the competitor's price (positive = above)."""
    names = list(episodes_by_method)
    gaps = [average_price_gap(eps)[1] for eps in episodes_by_method.values()]

    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.bar(names, gaps, color=[_color(n) or "#2ca02c" for n in names])
    ax.axhline(0, color="black", lw=1)
    ax.set_ylabel("Price gap to competitor (%)")
    ax.set_title("Average price gap (positive = we price above competitor)")
    ax.grid(axis="y", alpha=0.3)
    return _finish(fig, save_path)
