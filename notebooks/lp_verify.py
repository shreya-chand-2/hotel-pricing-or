"""P3: formula ko SciPy solver se verify karna + price vs revenue chart."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))  # parent folder se imports

import numpy as np
import matplotlib
matplotlib.use("Agg")  # window ke bina file mein save
import matplotlib.pyplot as plt

from config import PARAMS
from lp_pricing import get_lp_price, expected_demand


def solver_price(occupancy, comp_price, p=PARAMS):
    """Same problem, lekin numerical search se (formula use nahi karta).

    Golden-section search: range ko baar-baar chhota karta hai jab tak peak na mil jaye.
    """
    rooms_left = p["total_rooms"] * (1 - occupancy)

    def revenue(price):
        d = min(expected_demand(price, comp_price, p), rooms_left)  # demand rooms se zyada nahi
        return price * d

    lo, hi = p["price_floor"], p["price_ceiling"]
    phi = (5 ** 0.5 - 1) / 2  # golden ratio ~ 0.618
    x1, x2 = hi - phi * (hi - lo), lo + phi * (hi - lo)
    while hi - lo > 1e-6:
        if revenue(x1) < revenue(x2):   # peak x1 ke daayein taraf hai
            lo, x1 = x1, x2
            x2 = lo + phi * (hi - lo)
        else:                           # peak x2 ke baayein taraf hai
            hi, x2 = x2, x1
            x1 = hi - phi * (hi - lo)
    return (lo + hi) / 2


# ---- 1) Formula vs solver ----
print(f"{'occ':>5} {'comp':>6} {'formula':>9} {'solver':>9} {'diff':>7}")
for occ, comp in [(0.2, 3000), (0.6, 3000), (0.9, 3000), (0.9, 4500), (0.5, 2000)]:
    f, s = get_lp_price(occ, comp), solver_price(occ, comp)
    print(f"{occ:>5.0%} {comp:>6} {f:>9.1f} {s:>9.1f} {abs(f - s):>7.2f}")

# ---- 2) Price vs revenue curve ----
occ, comp = 0.6, 3000
rooms_left = PARAMS["total_rooms"] * (1 - occ)
prices = np.linspace(PARAMS["price_floor"], PARAMS["price_ceiling"], 300)
revenue = [p * min(expected_demand(p, comp), rooms_left) for p in prices]
best = get_lp_price(occ, comp)

plt.figure(figsize=(7, 4))
plt.plot(prices, revenue, label="Revenue")
plt.axvline(best, color="red", linestyle="--", label=f"Optimal price = {best:.0f}")
plt.xlabel("Price (INR)"); plt.ylabel("Revenue"); plt.legend()
plt.title(f"Price vs Revenue (occupancy={occ:.0%}, competitor={comp})")
plt.tight_layout()
out = os.path.join(os.path.dirname(__file__), "price_vs_revenue.png")
plt.savefig(out, dpi=150)
print("Chart saved:", out)