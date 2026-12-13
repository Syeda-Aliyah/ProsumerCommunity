# Task A: Mathematical models (prosumer and PV blocks)

Time step Δt = 1 h, so power [kW] and energy per step [kWh] are numerically equal. Index i = prosumer, t = hour.

## PV generation
P_pv(i,t) = P_peak,i · max(0, sin(π (h − h_rise)/(h_set − h_rise))) · (1 − c_d) · ε_t

- P_peak,i ~ U(2, 6) kWp; h_rise = 7, h_set = 17 (winter day, Turin latitude)
- c_d ~ U(0, 0.3): daily cloud factor; ε_t ~ N(1, 0.05): hourly noise
- 70 % of members own PV (`pv_share`)

## Load
L(i,t) = E_day,i · s(h) / Σ s(h) · η_t,  s(h) = 0.3 + 0.8 e^{−(h−8)²/4} + 1.2 e^{−(h−20)²/6}

- E_day,i ~ U(6, 14) kWh/day; η_t ~ N(1, 0.1); morning and evening residential peaks

## Price forecast
Retail price π_ret(t) by time-of-use band: F1 (08–19) 0.30, F2 (07–08, 19–23) 0.26, F3 (23–07) 0.22 €/kWh.
Feed-in tariff π_fit = 0.08 €/kWh. Any bilateral/local price must satisfy π_fit ≤ p ≤ π_ret(t).

## Battery (optional, ~30 % of PV owners)
SoC(t+1) = SoC(t) + η_c P_ch/C − P_dis/(η_d C)
with 0 ≤ P_ch, P_dis ≤ P_max, SoC_min ≤ SoC ≤ 1, η_c = η_d = 0.95, C ∈ {5, 10, 13.5} kWh, P_max = 3 kW.

## Self-balancing (priority rule)
1. Direct self-consumption: D = min(P_pv, L)
2. Excess E = P_pv − D charges the battery; missing M = L − D is covered by discharge
3. Surplus S = E − P_ch ≥ 0 (to sell), Deficit B = M − P_dis ≥ 0 (to buy); S·B = 0

Energy balance per step: P_pv + P_dis + B = L + P_ch + S (checked in the unit tests).

## Course notation and sign convention (L2)
Following the course: P_n(t) = Pc(t) − Pg(t) − Ps(t), with Pc = consumption (load), Pg = PV generation and Ps = storage output (discharge − charge). P > 0 means a withdrawal from the grid (buyer) and P < 0 an injection (seller). In the code, `Balance.power` follows this convention, and `Balance.net = −power` is used for offers.

## Prosumer agent attributes (L2)
- Attitude A_n = [μ_n, φ_n] ∈ [0,1]²: μ is the attitude toward economic benefit, φ the attitude toward comfort. Drawn from U(0,1) and meant to drive the quotation strategy in Task B.
- Bus (neighborhood circle): the network node, from 2 to 33 (IEEE 33-bus style, bus 1 = substation). Bilateral step 1 trades between prosumers at the same bus.
- Social circle: one of 5 groups. Bilateral step 2 trades within the social circle; what is left goes to the load aggregator.

## Interface for other tasks
```python
from prosumer import build_community
members, prices = build_community(n_prosumers=100, n_steps=24, seed=42)
for t in range(24):
    balances = [p.self_balance(t) for p in members]   # Balance objects
    # b.surplus / b.deficit / b.net -> Task B builds Offer(prosumer_id, side, qty_kWh, price)
    # p.bus, p.circle, p.mu, p.phi -> trading order and quotations
    # prices["retail"][t], prices["feed_in"][t] -> price bounds
```
