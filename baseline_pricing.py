"""Baseline pricing .

A simple rule-based benchmark with no optimization. DP and LP pricing are
compared against this to show how much value the optimization adds.
"""


def get_baseline_price(occupancy, comp_price, params) -> float:
    """Follow the competitor's price and adjust it based on occupancy.

    Rules:
        occupancy > 80%  -> price 10% above the competitor (rooms are filling up)
        occupancy < 50%  -> price 10% below the competitor (rooms are selling slowly)
        otherwise        -> match the competitor's price

    Args:
        occupancy:  fraction of rooms already sold, between 0 and 1.
        comp_price: the competitor's current price (INR per night).
        params:     the shared PARAMS dict from config.py.

    Returns:
        The price in INR, kept within price_floor and price_ceiling.
    """
    if occupancy > 0.80:
        price = comp_price * 1.10
    elif occupancy < 0.50:
        price = comp_price * 0.90
    else:
        price = comp_price

    return float(min(max(price, params["price_floor"]), params["price_ceiling"]))