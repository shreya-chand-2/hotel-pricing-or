"""Shared config (owner: P1). Sab modules yahin se params lete hain.

NOTE: Ye starter values hain, P1 final karega. Baaki log isko edit na karein.
"""
# Global parameters (hotel, demand model, competitor, simulation)
PARAMS = {
    # ---------------- Hotel ----------------
    "total_rooms": 100,        # Rooms available to sell in one season
    "horizon_days": 30,        # Booking window in days
    "price_floor": 1500.0,     # Minimum price, INR per night
    "price_ceiling": 6000.0,   # Maximum price, INR per night
    "price_step": 100.0,       # NEW: gap between prices in DP's price grid (DP only)

    # ---------------- Linear demand: D = a - b*price + c*comp_price ----------------
    "demand_a": 5.5,          # Base demand (requests/day) when prices are zero
    "demand_b": 0.0015,         # Own-price effect: demand lost per ₹1 price increase
    "demand_c": 0.001,         # Competitor effect: demand gained per ₹1 competitor increase

    # ---------------- Competitor price ----------------
    "comp_mean": 3500.0,       # NEW: competitor's average price
    "comp_std": 300.0,         # NEW: day-to-day fluctuation of competitor's price

    # ---------------- Simulation control ----------------
    "n_sims": 1000,            # NEW: number of seasons simulated
    "seed": 42,                # NEW: same seed for every method = fair comparison
}

