# Season simulation engine used to evaluate pricing methods
import numpy as np
from config import PARAMS
from data_generator import demand_rate, generate_competitor_prices


def run_episode(pricing_fn, mode, params=PARAMS, seed=None):
    """
    Simulate one full booking season.
    mode = "dp"  -> pricing_fn(days_left, rooms_left, comp_price, params)   (P2)
    mode = "occ" -> pricing_fn(occupancy, comp_price, params)               (P3, P4)
    """
    rng = np.random.default_rng(seed)
    total = params["total_rooms"]
    rooms_left = total
    revenue = 0.0
    comp_prices = generate_competitor_prices(params, rng)

    for t in range(params["horizon_days"]):
        days_left = params["horizon_days"] - t
        comp = float(comp_prices[t])

        if mode == "dp":
            price = pricing_fn(days_left, rooms_left, comp, params)
        else:
            occupancy = (total - rooms_left) / total
            price = pricing_fn(occupancy, comp, params)

        price = float(np.clip(price, params["price_floor"], params["price_ceiling"]))
        requests = rng.poisson(demand_rate(price, comp, params))
        sold = min(rooms_left, requests)
        rooms_left -= sold
        revenue += sold * price

    occupancy_final = (total - rooms_left) / total
    return revenue, occupancy_final


def run_simulation(pricing_fn, mode, params=PARAMS):
    """Run n_sims seasons. Same seeds for every method, so comparison is fair."""
    revenues, occupancies = [], []
    for i in range(params["n_sims"]):
        rev, occ = run_episode(pricing_fn, mode, params, seed=params["seed"] + i)
        revenues.append(rev)
        occupancies.append(occ)
    return {
        "mean_revenue": float(np.mean(revenues)),
        "std_revenue": float(np.std(revenues)),
        "mean_occupancy": float(np.mean(occupancies)),
        "revenues": revenues,   # P4 can use this for plots
    }