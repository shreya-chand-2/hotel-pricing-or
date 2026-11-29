# Real-Time Hotel Room Pricing using Operations Research

## 1. Problem
A hotel sells a fixed number of rooms over a 30-day booking window. Every day it picks a price.
A higher price earns more per room but lowers demand; unsold rooms earn nothing at the end of the season.
The competitor's price changes every day and also affects our demand.
Goal: choose prices that maximize total season revenue.

## 2. Model
- Demand per day (Poisson mean): `D = a - b * price + c * competitor_price`
- Parameters (`config.py`): 100 rooms, 30 days, price between 1,500 and 6,000 INR, a = 5.5, b = 0.0015, c = 0.001.
- Competitor price: Normal(3,500, 300) each day, clipped to the price limits.
- Evaluation: 1,000 simulated seasons; every method sees the same random seeds, so the comparison is fair.

## 3. Methods
**Baseline (rule-based).** Follow the competitor. If occupancy > 80% charge 10% more, if < 50% charge 10% less.
No optimization; it is the benchmark.

**Linear / Nonlinear Optimization.** Each day maximize revenue `R(p) = p * D(p)`, a concave quadratic,
subject to the price limits and a capacity limit `D(p) <= min(rooms left, daily quota)`.
Closed form: `p* = (a + c * comp_price) / (2b)`, then clipped to the constraints.
It looks only at today's situation.

**Dynamic Programming.** State = (days left, rooms left). The value function is computed backwards
over a price grid (step 100 INR) with Poisson demand, so the price today accounts for what the
remaining rooms are worth tomorrow.

## 4. Metrics
Revenue, occupancy, RevPAR (revenue / total rooms), ADR (revenue / rooms sold),
and the price gap to the competitor (`metrics.py`).

## 5. Results

| Method | Mean revenue (INR) | 95% CI | Uplift vs baseline | Occupancy | RevPAR | ADR | Price gap |
|---|---|---|---|---|---|---|---|
| Baseline | 335,486 | ±534 | 0.0% | 99.7% | 3,355 | 3,366 | -0.9% |
| LP | 363,443 | ±1,337 | +8.3% | 96.1% | 3,634 | 3,784 | +10.3% |
| DP | 369,295 | ±1,391 | +10.1% | 97.9% | 3,693 | 3,771 | +9.2% |

Figures: `figures/revenue_comparison.png`, `figures/revenue_distribution.png`,
`figures/price_vs_time.png`, `figures/occupancy_vs_time.png`, `figures/price_gap.png`.

## 6. Discussion
- **DP earns the most (+10.1%)**, LP is close (+8.3%). The DP-LP gap (about 5,850 INR) is larger than
  the confidence intervals, so DP's advantage is real but small.
- **Baseline fills almost every room but sells too cheaply.** It starts below the competitor
  (about 3,150 INR) and only raises prices once occupancy climbs, so it leaves revenue unclaimed.
- **LP and DP charge about 9-10% above the competitor** for most of the season and accept slightly lower occupancy.
  ADR is about 12% higher than the baseline, which more than pays for the rooms not sold.
- **End of season behaviour differs.** LP raises its price sharply in the last days (to about 4,700 INR on average).
  DP does the opposite and lowers its price to sell the remaining rooms, because unsold rooms are worth nothing after the horizon.
- **Risk.** LP and DP have a revenue standard deviation of about 21,000-22,000 INR against 8,600 for the baseline,
  so the optimized methods earn more on average but vary more from season to season.

## 7. Limitations
- Demand is assumed linear with known parameters; real demand must be estimated and changes over time.
- The competitor's price is random noise here; it has no trend or reaction to our price.
- One room type, no cancellations, no weekday or seasonal effects.

## 8. Conclusion
Both OR techniques beat the rule-based baseline in revenue per room. Dynamic Programming gives the best
result because it plans for the whole season, while the LP method is simpler, faster and gets most of the gain.

## 9. How to reproduce
```bash
pip install -r requirements.txt
python run_comparison.py
```
