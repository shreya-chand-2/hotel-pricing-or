# Linear demand model and synthetic data generation
import os
import numpy as np
import pandas as pd
from config import PARAMS


def demand_rate(price, comp_price, params=PARAMS):
    """Expected booking requests per day: D = a - b*price + c*comp_price."""
    d = params["demand_a"] - params["demand_b"] * price + params["demand_c"] * comp_price
    return max(0.0, d)  # demand cannot be negative


def generate_competitor_prices(params=PARAMS, rng=None):
    """One competitor price per day of the booking window, kept inside the price limits."""
    rng = rng if rng is not None else np.random.default_rng(params["seed"])
    prices = rng.normal(params["comp_mean"], params["comp_std"], params["horizon_days"])
    return np.clip(prices, params["price_floor"], params["price_ceiling"])


def generate_dataset(n_days=365, params=PARAMS):
    """Synthetic historical data: price, competitor price, bookings."""
    rng = np.random.default_rng(params["seed"])
    rows = []
    for day in range(n_days):
        comp = float(np.clip(rng.normal(params["comp_mean"], params["comp_std"]),
                             params["price_floor"], params["price_ceiling"]))
        price = rng.uniform(params["price_floor"], params["price_ceiling"])
        bookings = rng.poisson(demand_rate(price, comp, params))
        rows.append({"day": day, "price": round(price, 2),
                     "comp_price": round(comp, 2), "bookings": int(bookings)})
    return pd.DataFrame(rows)


if __name__ == "__main__":
    os.makedirs("data", exist_ok=True)
    df = generate_dataset()
    df.to_csv("data/hotel_data.csv", index=False)
    print(df.head())
    print(f"Saved {len(df)} rows to data/hotel_data.csv")