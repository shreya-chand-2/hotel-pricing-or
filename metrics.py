"""Metrics for comparing pricing methods (owner: P4).

Two kinds of functions live here:

1. Summary metrics, computed from the dict returned by
   simulation.run_simulation():
       summarize(), compare_methods()

2. Day-by-day tracking, needed for price-vs-time charts and the
   price gap to the competitor. simulation.py only returns season totals,
   so track_episode() replays a season with the SAME random numbers and
   records every day:
       track_episode(), track_many(), average_price_gap()
"""
import numpy as np
import pandas as pd

from config import PARAMS
from data_generator import demand_rate, generate_competitor_prices


# ---------------------------------------------------------------------------
# 1. Summary metrics (from run_simulation output)
# ---------------------------------------------------------------------------
def summarize(result, params=PARAMS):
    """Turn one run_simulation() result into a dict of headline metrics.

    Metrics:
        mean_revenue   average total revenue per season (INR)
        std_revenue    spread of revenue across seasons
        ci95           95% confidence half-width of the mean revenue
        mean_occupancy average share of rooms sold (0 to 1)
        revpar         revenue per available room = revenue / total rooms
        adr            average daily rate = revenue / rooms sold
    """
    total_rooms = params["total_rooms"]
    revenues = np.asarray(result["revenues"], dtype=float)
    mean_rev = float(result["mean_revenue"])
    rooms_sold = result["mean_occupancy"] * total_rooms

    return {
        "mean_revenue": mean_rev,
        "std_revenue": float(result["std_revenue"]),
        "ci95": float(1.96 * revenues.std(ddof=1) / np.sqrt(len(revenues))),
        "mean_occupancy": float(result["mean_occupancy"]),
        "revpar": mean_rev / total_rooms,
        "adr": mean_rev / rooms_sold if rooms_sold > 0 else 0.0,
    }


def compare_methods(results, params=PARAMS, baseline="Baseline"):
    """Build one comparison table.

    results:  {"DP": run_simulation(...), "LP": ..., "Baseline": ...}
    baseline: name of the method used as the benchmark.

    Adds revenue_uplift_pct = % revenue gain over the baseline.
    """
    table = pd.DataFrame({name: summarize(res, params)
                          for name, res in results.items()}).T
    if baseline in table.index:
        base = table.loc[baseline, "mean_revenue"]
        table["revenue_uplift_pct"] = (table["mean_revenue"] / base - 1) * 100
    return table.round(3)


# ---------------------------------------------------------------------------
# 2. Day-by-day tracking (for charts and the competitor price gap)
# ---------------------------------------------------------------------------
def track_episode(pricing_fn, mode, params=PARAMS, seed=None):
    """Replay one season and record every day.

    Uses exactly the same random-number order as simulation.run_episode(),
    so the same seed gives the same competitor prices and bookings.

    mode = "dp"  -> pricing_fn(days_left, rooms_left, comp_price, params)
    mode = "occ" -> pricing_fn(occupancy, comp_price, params)

    Returns a DataFrame with one row per day and columns:
        day, days_left, rooms_left, occupancy, comp_price, price, sold, revenue
    (rooms_left and occupancy are the values BEFORE that day's bookings.)
    """
    rng = np.random.default_rng(seed)
    total = params["total_rooms"]
    rooms_left = total
    comp_prices = generate_competitor_prices(params, rng)

    rows = []
    for t in range(params["horizon_days"]):
        days_left = params["horizon_days"] - t
        comp = float(comp_prices[t])
        occupancy = (total - rooms_left) / total

        if mode == "dp":
            price = pricing_fn(days_left, rooms_left, comp, params)
        else:
            price = pricing_fn(occupancy, comp, params)

        price = float(np.clip(price, params["price_floor"], params["price_ceiling"]))
        requests = rng.poisson(demand_rate(price, comp, params))
        sold = min(rooms_left, requests)

        rows.append({
            "day": t + 1,
            "days_left": days_left,
            "rooms_left": rooms_left,
            "occupancy": occupancy,
            "comp_price": comp,
            "price": price,
            "sold": int(sold),
            "revenue": float(sold * price),
        })
        rooms_left -= sold

    return pd.DataFrame(rows)


def track_many(pricing_fn, mode, params=PARAMS, n=200):
    """Track n seasons with the same seeds simulation.run_simulation() uses.

    Returns a list of DataFrames (one per season).
    """
    return [track_episode(pricing_fn, mode, params, seed=params["seed"] + i)
            for i in range(n)]


def daily_average(episodes, column):
    """Average one column across seasons, for each day (index = day)."""
    return pd.concat([e.set_index("day")[column] for e in episodes], axis=1).mean(axis=1)


def average_price_gap(episodes):
    """Average gap between our price and the competitor's price.

    Returns (gap_inr, gap_pct): positive means we price above the competitor.
    """
    gaps = pd.concat([e["price"] - e["comp_price"] for e in episodes])
    pct = pd.concat([(e["price"] - e["comp_price"]) / e["comp_price"] * 100
                     for e in episodes])
    return float(gaps.mean()), float(pct.mean())


if __name__ == "__main__":
    from baseline_pricing import get_baseline_price
    from simulation import run_simulation

    res = run_simulation(get_baseline_price, "occ", PARAMS)
    print(summarize(res, PARAMS))