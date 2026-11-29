"""P3: Sensitivity analysis - how the optimal price moves when one input changes."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from config import PARAMS
from lp_pricing import get_lp_price


def unconstrained_price(comp_price, p):
    """Best price ignoring all limits: (a + c*comp) / (2b)."""
    return (p["demand_a"] + p["demand_c"] * comp_price) / (2 * p["demand_b"])


# ---- 1) Effect of competitor price ----
comps = np.arange(2500, 4501, 500)
print("Competitor price vs optimal price (occupancy = 40%)")
print(f"{'comp':>6} {'p* (no limits)':>15} {'final price':>12}")
final_c = []
for comp in comps:
    fp = get_lp_price(0.4, comp)
    final_c.append(fp)
    print(f"{comp:>6} {unconstrained_price(comp, PARAMS):>15.1f} {fp:>12.1f}")

# ---- 2) Effect of price sensitivity b ----
print("\nPrice sensitivity b vs optimal price (comp = 3500, occupancy = 0%)")
print(f"{'b':>8} {'final price':>12}")
bs = np.array([0.001, 0.00125, 0.0015, 0.002, 0.0025, 0.003])
final_b = []
for b in bs:
    q = dict(PARAMS, demand_b=float(b))
    fp = get_lp_price(0.0, 3500, q)
    final_b.append(fp)
    print(f"{b:>8.5f} {fp:>12.1f}")

# ---- 3) Effect of occupancy ----
print("\nOccupancy vs optimal price (comp = 3500)")
print(f"{'occ':>5} {'final price':>12}")
occs = np.array([0.0, 0.5, 0.9, 0.95, 0.96, 0.97, 0.98, 0.99])
final_o = []
for occ in occs:
    fp = get_lp_price(float(occ), 3500)
    final_o.append(fp)
    print(f"{occ:>5.0%} {fp:>12.1f}")

# ---- Chart: 3 panels ----
fig, ax = plt.subplots(1, 3, figsize=(13, 3.8))
ax[0].plot(comps, final_c, marker="o"); ax[0].set_title("Competitor price up -> our price")
ax[0].set_xlabel("Competitor price"); ax[0].set_ylabel("Optimal price")
ax[1].plot(bs, final_b, marker="o", color="tab:orange"); ax[1].set_title("Price sensitivity b up -> our price")
ax[1].set_xlabel("b")
ax[2].plot(occs * 100, final_o, marker="o", color="tab:green"); ax[2].set_title("Occupancy up -> our price")
ax[2].set_xlabel("Occupancy (%)")
plt.tight_layout()
out = os.path.join(os.path.dirname(__file__), "sensitivity.png")
plt.savefig(out, dpi=150)
print("\nChart saved:", out)