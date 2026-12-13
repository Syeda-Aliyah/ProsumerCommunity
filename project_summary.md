# Prosumer Community Simulator: Project Summary

## 1. Overview

A Python simulator of a prosumer community (~100 prosumers) in which each prosumer balances its energy through three steps: (1) self-balancing, (2) self-organized **bilateral trading**, (3) local market via a load aggregator. Every agreed transaction is recorded on a **proof-of-stake** blockchain with at least 10 validators. A regulator applies rules to push the community toward one chosen objective.

- **Language:** Python
- **Team size:** 4
- **Simulation length:** at least 24 time steps (1 hour per step)
- **Internal deadline:** before 2027
- **Official submission:** zip (slides + code + README) by **8 Jan 2027** to the course "elaborati"
- **Presentation:** around the week of 10 Jan, with a live demo of the simulator, fewer than 10 slides

## 2. Focus and Scope

| Area | Our choice |
|---|---|
| Trading | Bilateral negotiation, matched by sorting prices (no optimization needed) |
| Fallback | Local market via aggregator, ranked buyer and seller prices |
| Blockchain | Proof-of-stake, 10+ validators, stake-weighted selection, rewards and slashing |
| Regulator objective | To be decided (suggested: maximize self-organized trading) |
| Regulator rules | Rewards, temporary trading bans, stake slashing, expulsion |

## 3. Simulation Workflow (per time step)

1. Generate PV output, load and price forecast for each prosumer
2. Self-balance, leaving a surplus or deficit per prosumer
3. Bilateral negotiation: sellers post offers, buyers post bids, match by price sorting
4. Local market clears the remaining imbalance; leftovers go to the main grid at the tariff
5. Regulator checks behavior and applies rewards or penalties
6. Transactions are bundled into a block, a validator is selected by stake, the block is validated, and rewards or slashing are applied
7. Log metrics (cost, renewable usage, share of bilateral trading, validator earnings)

## 4. Team Roles and Responsibilities

### Member A: Data and Prosumer Models
- Build PV generation, load profiles and price forecast
- Implement the `Prosumer` class (PV, load, optional battery)
- Implement self-balancing logic and compute surplus/deficit each step
- Document the mathematical models for the prosumer and PV blocks
- **Deliverables:** `data.py`, `prosumer.py`, unit tests

### Member B: Bilateral Trading and Local Market
- Define how prosumers choose quantity, price and counterparty
- Implement offer/bid generation and sorting-based matching
- Implement the local market clearing and the grid fallback
- Ensure price bounds (feed-in tariff to retail price) and energy conservation
- Document the trading model
- **Deliverables:** `bilateral.py`, `local_market.py`, unit tests

### Member C: Proof-of-Stake Blockchain
- Implement blocks, hashing and the chain structure
- Create 10+ validators with stakes and stake-weighted selection
- Implement block validation, rewards and slashing, plus a chain integrity check
- Provide an interface that takes a list of transactions and returns a committed block
- Document the PoS model
- **Deliverables:** `blockchain.py`, unit tests

### Member D: Regulator, Integration and Reporting
- Define the regulator's objective and rules
- Write the main simulation loop and `config.py`
- Collect metrics and produce plots (`metrics.py`)
- Own the repository, `requirements.txt`, README and run instructions
- Lead the integration and the final slide deck
- **Deliverables:** `regulator.py`, `main.py`, `config.py`, `metrics.py`, `README.md`

### Shared Responsibilities
- Everyone writes the slides for their own module and prepares to present it
- Everyone reviews at least one other member's code
- Everyone attends the integration sessions and the demo rehearsal

## 5. Shared Interfaces (agree in week 1)

- `Offer(prosumer_id, side, qty_kWh, price)`
- `Transaction(buyer_id, seller_id, qty_kWh, price, step, market_type)`
- `Block(index, timestamp, transactions, prev_hash, validator_id, hash)`

## 6. Timeline

| Dates | Goal |
|---|---|
| 30 Nov – 6 Dec | Agree on the spec and interfaces, create the repo with stubs |
| 7 – 13 Dec | Finish each module with its own tests, fix the regulator rules |
| 14 – 20 Dec | Integrate and run a full 24-step simulation, fix bugs |
| 21 – 27 Dec | Run experiments (with/without regulator, different stake distributions), make plots, start slides |
| 28 Dec – 3 Jan | Polish, write the README, rehearse the live demo |
| 4 – 8 Jan | Buffer, final check on a clean machine, submit the zip |

## 7. Repository Structure

```
prosumer_sim/
├── main.py
├── config.py
├── prosumer.py
├── data.py
├── bilateral.py
├── local_market.py
├── regulator.py
├── blockchain.py
├── metrics.py
├── requirements.txt
└── README.md
```

## 8. Slide Outline (fewer than 10 slides)

1. Community layout: players, assumptions, objective, control strategy (1–2 slides)
2. Mathematical models for each player (2–3 slides)
3. Simulation results (2 slides)
4. Discussion (1 slide)
5. Conclusion (1 slide)

## 9. Submission Checklist

- [ ] Code runs from a clean environment using the README instructions
- [ ] At least 100 prosumers and 24 steps
- [ ] At least 10 validators, every transaction recorded on chain
- [ ] Slides under 10, covering all required sections
- [ ] Zip contains slides, source code, setup and run instructions
- [ ] Live demo rehearsed
- [ ] Submitted by 8 Jan 2027
