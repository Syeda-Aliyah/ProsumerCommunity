# Prosumer Community Simulator

Group project for the Smart Grids course at Politecnico di Torino. We simulate a community of 100 prosumers over 24 hourly steps. Each prosumer first balances its own energy. Whatever is left is traded bilaterally, then on a local market through an aggregator, and finally with the grid. Every transaction is recorded on a proof-of-stake blockchain, and a regulator steers the community toward one objective.

The work is split into four tasks:

| Task | Content | Files |
|---|---|---|
| A | Data and prosumer models | `src/data.py`, `src/prosumer.py`, `tests/test_task_a.py`, `docs/MODELS.md`, `notebooks/task_a_demo.ipynb` |
| B | Bilateral trading and local market | `src/bilateral.py`, `src/local_market.py` |
| C | Proof-of-stake blockchain | `src/blockchain.py` |
| D | Regulator, integration and reporting | `src/regulator.py`, `src/main.py` |

## How to run

```
pip install -r requirements.txt
pytest -q                      # unit tests
python src/prosumer.py         # hourly surplus/deficit of the community
jupyter notebook notebooks/task_a_demo.ipynb
```

## Task A: what I did and why

My part produces the input of the whole simulation. Every other task starts from the surplus or deficit that each prosumer has after balancing its own energy, so I needed it to be simple, reproducible and easy to call.

**Data (`data.py`).** I did not have measured data for 100 households, so I generated synthetic profiles with numpy and a fixed seed. That way everyone in the group gets the same numbers on every run.
- PV follows a half-sine between sunrise and sunset, scaled by a peak power between 2 and 6 kWp, with a daily cloud factor and some hourly noise. It is the simplest shape that still captures that production is zero at night and peaks at noon. About 70% of the members own panels and the rest are pure consumers, which gives us real buyers and sellers.
- The load is a base level plus a morning and an evening peak. This is the typical residential pattern, and it is the reason why PV and demand do not line up.
- Prices use time-of-use bands similar to the Italian F1/F2/F3, plus a feed-in tariff. These two values give Task B its price bounds: nobody should sell to a neighbour for less than the feed-in tariff, or buy for more than the retail price.

**Prosumer model (`prosumer.py`).** Each `Prosumer` has its PV and load series, and about 30% of the PV owners also have a battery. The battery model includes capacity, power limit, charge and discharge efficiency, and a minimum state of charge. Self-balancing follows a fixed priority: PV first supplies the household's own load, then charges the battery. Any remaining demand is covered by the battery first. Whatever is left becomes the surplus to sell or the deficit to buy, never both at the same time. I chose a rule instead of an optimisation because it is transparent, fast for 100 prosumers, and easy to explain in the slides.

**Tests (`tests/test_task_a.py`).** The most important test checks the energy balance for every prosumer at every hour: PV + discharge + import = load + charge + export. The other tests check that PV is zero at night, that the battery respects its limits, that prices stay within their bounds, and that the same seed gives the same data.

**Models and demo.** `docs/MODELS.md` contains the equations for the slides. The notebook runs the models, plots the results, and lists what I observed and what it means for the other tasks. The main finding is that the community produces more than it consumes over the day, but in the wrong hours. Only about 96 kWh can be matched within the same hour, so storage matters at least as much as trading.

## Interface for the other tasks

```python
from prosumer import build_community
members, prices = build_community(n_prosumers=100, n_steps=24, seed=42)
for t in range(24):
    balances = [p.self_balance(t) for p in members]   # b.surplus, b.deficit, b.net
    lo, hi = prices["feed_in"][t], prices["retail"][t]  # price bounds for trading
```
