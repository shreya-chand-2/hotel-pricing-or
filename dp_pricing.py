"""
dp_pricing.py  -  Technique 1: Dynamic Programming 

IDEA IN ONE LINE
    A hotel room is perishable: an unsold room after the season earns nothing.
    So the best price depends on (a) days left and (b) rooms left.
    DP computes the best price for every such situation by working BACKWARDS
    from the last day (backward induction).

MODEL
    State    : (t, r) = (days_left, rooms_left)
    Action   : a price p from the grid  price_floor, +price_step, ... price_ceiling
    Demand   : requests per day ~ Poisson(D),  D = max(0, a - b*p + c*comp_price)
               (the same linear demand as in config.py)
    Bellman  : V(t, r) = max_p  E[ p*sold + V(t-1, r - sold) ],
               sold = min(requests, r),  V(0, r) = 0

    Competitor price changes every day and the future is unknown, so:
      * FUTURE days are planned with the competitor's AVERAGE price (comp_mean)
        -> this gives one table V(t, r), computed once and cached.
      * TODAY we use the competitor price we actually observe.
    So  price_today = argmax_p [ p * E[sold today] + E[ V(t-1, r - sold) ] ]

PUBLIC FUNCTION (signature fixed by the team):
    get_dp_price(days_left, rooms_left, comp_price, params) -> float
"""
import math
from functools import lru_cache

import numpy as np


def _read_params(params):
    """The only place that reads config.PARAMS."""
    return dict(
        rooms=int(params["total_rooms"]),
        horizon=int(params["horizon_days"]),
        floor=float(params["price_floor"]),
        ceil=float(params["price_ceiling"]),
        step=float(params["price_step"]),
        a=float(params["demand_a"]),
        b=float(params["demand_b"]),
        c=float(params["demand_c"]),
        comp_mean=float(params["comp_mean"]),
    )


def _price_grid(floor, ceil, step):
    return np.arange(floor, ceil + step / 2, step)


def _poisson_pmf(lam, K):
    """pmf of Poisson(lam) for k = 0..K; lam is an array. Tail mass goes to k = K."""
    ks = np.arange(K + 1)
    lg = np.array([math.lgamma(k + 1) for k in ks])
    lam = np.maximum(lam, 1e-9)[:, None]
    pmf = np.exp(ks[None, :] * np.log(lam) - lam - lg[None, :])
    pmf[:, -1] += 1.0 - pmf.sum(axis=1)
    return pmf


@lru_cache(maxsize=16)
def _solve(T, R, floor, ceil, step, a, b, c, comp_mean):
    """Backward induction using the average competitor price.
    Returns V[t, r], best_price[t, r] and the price grid."""
    prices = _price_grid(floor, ceil, step)
    lam = np.maximum(0.0, a - b * prices + c * comp_mean)
    K = int(min(R, lam.max() + 6 * math.sqrt(max(lam.max(), 1)) + 5))
    pmf = _poisson_pmf(lam, K)                                   # (n_prices, K+1)
    r_grid = np.arange(R + 1)[:, None]
    sold = np.minimum(np.arange(K + 1)[None, :], r_grid)         # (R+1, K+1)
    left = r_grid - sold

    V = np.zeros((T + 1, R + 1))
    best_p = np.full((T + 1, R + 1), prices[0])
    for t in range(1, T + 1):
        today = prices[:, None] * (pmf @ sold.T)                 # expected revenue today
        future = pmf @ V[t - 1][left].T                          # expected value of tomorrow
        total = today + future
        j = total.argmax(axis=0)
        V[t] = total[j, np.arange(R + 1)]
        best_p[t] = prices[j]
    return V, best_p, prices


def _tables(params, days_left=0, rooms_left=0):
    p = _read_params(params)
    T, R = max(p["horizon"], days_left), max(p["rooms"], rooms_left)
    key = (T, R, p["floor"], p["ceil"], p["step"], p["a"], p["b"], p["c"], p["comp_mean"])
    return p, _solve(*key)


def get_dp_price(days_left, rooms_left, comp_price, params):
    """Best price today, given days left, rooms left and today's competitor price."""
    days_left, rooms_left = int(days_left), int(rooms_left)
    p, (V, _, prices) = _tables(params, days_left, rooms_left)
    if days_left <= 0 or rooms_left <= 0:
        return float(np.clip(comp_price, p["floor"], p["ceil"]))

    lam = np.maximum(0.0, p["a"] - p["b"] * prices + p["c"] * float(comp_price))
    K = min(rooms_left, int(lam.max() + 6 * math.sqrt(max(lam.max(), 1)) + 5))
    pmf = _poisson_pmf(lam, K)
    sold = np.minimum(np.arange(K + 1), rooms_left)
    value = prices * (pmf @ sold) + pmf @ V[days_left - 1][rooms_left - sold]
    return float(prices[int(value.argmax())])


def get_dp_tables(params):
    """For the notebook: V, best_price (at average competitor price), price grid."""
    return _tables(params)[1]


if __name__ == "__main__":
    import sys; sys.path.append(".")
    from config import PARAMS
    for d, r, c in [(30, 100, 3500), (15, 100, 3500), (5, 20, 3500), (5, 5, 3500),
                    (1, 3, 3500), (10, 50, 3000), (10, 50, 4000)]:
        print(f"days_left={d:2d} rooms_left={r:3d} comp={c} -> price = Rs {get_dp_price(d, r, c, PARAMS):.0f}")