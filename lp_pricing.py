"""Technique 2: Linear / Nonlinear Optimization pricing (owner: P3).

Model
-----
Demand:     D(p) = a - b*p + c*p_comp
Objective:  maximize  R(p) = p * D(p)
Constraints:
    price_floor <= p <= price_ceiling
    D(p) <= capacity              (capacity: min(rooms left, daily sales quota))

R(p) is a concave quadratic, so a closed-form solution exists:
    dR/dp = a + c*p_comp - 2*b*p = 0   =>   p* = (a + c*p_comp) / (2b)
The result is then clipped to the constraints.
The daily capacity is min(rooms_left, total_rooms / horizon_days): we never plan to sell
more than the rooms left, nor more per day than the quota that spreads all rooms evenly
over the booking window. The capacity constraint D(p) <= capacity gives a lower bound:
    p >= (a + c*p_comp - capacity) / b
"""

from config import PARAMS


def daily_capacity(occupancy, params=None):
    """Rooms we are willing to sell today: min(rooms left, even daily quota)."""
    p = params or PARAMS
    rooms_left = p["total_rooms"] * (1.0 - occupancy)
    daily_quota = p["total_rooms"] / p["horizon_days"]
    return min(rooms_left, daily_quota)


def get_lp_price(occupancy, comp_price, params=None):
    """Return the revenue-maximizing price.

    occupancy  : float in [0, 1], share of rooms currently booked
    comp_price : competitor's current rate
    params     : dict (default: config.PARAMS)
    """
    p = params or PARAMS
    a, b, c = p["demand_a"], p["demand_b"], p["demand_c"]
    capacity = daily_capacity(occupancy, p)

    # 1) Unconstrained revenue-maximizing price
    p_star = (a + c * comp_price) / (2.0 * b)

    # 2) Capacity constraint: lower bound on price
    p_capacity = (a + c * comp_price - capacity) / b

    # 3) Bounds: floor/ceiling + capacity
    lower = max(p["price_floor"], p_capacity)
    upper = p["price_ceiling"]
    return min(max(p_star, lower), upper)


def expected_demand(price, comp_price, params=None):
    """Expected demand (number of rooms) at a given price; never negative."""
    p = params or PARAMS
    return max(0.0, p["demand_a"] - p["demand_b"] * price + p["demand_c"] * comp_price)


if __name__ == "__main__":
    for occ, comp in [(0.2, 3000), (0.6, 3000), (0.9, 3000), (0.9, 4500)]:
        price = get_lp_price(occ, comp)
        d = expected_demand(price, comp)
        print(f"occupancy={occ:.0%} comp={comp} -> price={price:.0f}, demand={d:.1f}, revenue={price*d:.0f}")