"""Shared config (owner: P1). Sab modules yahin se params lete hain.

NOTE: Ye starter values hain, P1 final karega. Baaki log isko edit na karein.
"""

PARAMS = {
    # Hotel
    "total_rooms": 100,
    "price_floor": 1500.0,    # INR per night
    "price_ceiling": 6000.0,
    "horizon_days": 30,

    # Linear demand model: D = a - b * price + c * comp_price
    "demand_a": 120.0,
    "demand_b": 0.03,
    "demand_c": 0.02,
}
