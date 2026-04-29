# Trading Bot: High-Level Architecture Design

> All components are implemented from scratch by the team using the building blocks defined in the CITS4404 project specification. No external bot frameworks, ML libraries, or third-party optimisation libraries are used.

---

## Architecture Overview

![Three-Layer Trading Bot Architecture](architecture-diagram.png)

*Figure 1: Three-layer trading bot architecture. Layer 1 generates WMA-filtered signals from OHLCV data. Layer 2 combines them into composite HIGH/LOW signals and detects crossovers to produce BUY/SELL/HOLD decisions. Layer 3 uses population-based nature-inspired algorithms to optimise the full parameter vector θ via back-testing.*

---

## Code Structure

| Layer | File | Owner |
|-------|------|-------|
| Data acquisition | `jacob_data.py` | Jacob |
| Layer 1 — WMA filters | `bot/filters.py` | Zaya |
| Layer 2 — Signals + crossover | `bot/signals.py` | Zaya |
| Layer 2 — Back-test / fitness | `bot/backtest.py` | Zaya |
| Layer 3 — PSO | `optimizers/pso.py` | QiMing |
| Layer 3 — DE | `optimizers/de.py` | Janelle |
| Layer 3 — Baseline | `optimizers/random_search.py` | (shared) |
| Integration + results | `main.ipynb` | Zaya |

---

## Layer 1 — Data & Signal Generation

### Data Source

Bitcoin OHLCV daily data fetched automatically via **yfinance** (Yahoo Finance).
No manual download required — `python jacob_data.py` handles everything.

| Split | Date range | Purpose |
|-------|-----------|---------|
| **Training** | Sep 2014 – Dec 2019 (1,932 rows) | Optimiser evaluations — repeated use |
| **Test** | Jan 2020 – Dec 2022 (1,095 rows) | Final evaluation — used **once** only |

### WMA Filters

Price series P is passed through three filter types, each implemented as a discrete convolution (`bot/filters.py`):

```
wma(P, N, kernel)  =  np.convolve( pad(P, N),  kernel,  'valid' )
```

`pad(P, N)` extends P with N-1 mirror-flipped values at the left edge so the window is filled at t=0 (spec Section 2.1).

| Filter | Kernel shape | Parameters | Characteristic |
|--------|-------------|------------|----------------|
| **SMA** — boxcar | `K = 1/N` flat | window N | Equal weight; most smoothing |
| **LMA** — triangle | `K ∝ (1 − k/N)` | window N | Linear decay; more responsive than SMA |
| **EMA** — exponential | `K = α(1−α)^k` normalised | window N, decay α | Most responsive; tails off gently |

Spec equations: SMA → eq. 2, LMA → eq. 4, EMA → eq. 5, convolution → eq. 3.

---

## Layer 2 — Strategy Logic

### Composite Signal Design

Each of the HIGH (fast) and LOW (slow) signals is a weighted mixture of all three filter types (`bot/signals.py`, spec eq. 7):

```
HIGH = ( w₁·SMA(d₁) + w₂·LMA(d₂) + w₃·EMA(d₃, α) ) / (w₁ + w₂ + w₃)

LOW  = ( w₄·SMA(d₄) + w₅·LMA(d₅) + w₆·EMA(d₆, β) ) / (w₄ + w₅ + w₆)
```

After optimisation, inspecting the weights reveals which filter type the algorithm favoured.

### Parameter Vector θ (14-D)

```
θ = [ w₁, w₂, w₃,  d₁, d₂, d₃,  α,
      w₄, w₅, w₆,  d₄, d₅, d₆,  β ]
```

| Group | Parameters | Bounds |
|-------|-----------|--------|
| HIGH weights | w₁, w₂, w₃ | (0.001, 5.0) |
| HIGH windows | d₁, d₂, d₃ | (2, 80) — kept small for fast signal |
| HIGH EMA decay | α | (0.01, 0.99) |
| LOW weights | w₄, w₅, w₆ | (0.001, 5.0) |
| LOW windows | d₄, d₅, d₆ | (10, 300) — kept large for slow signal |
| LOW EMA decay | β | (0.01, 0.99) |

### Crossover Detection

```
D[t] = HIGH[t] − LOW[t]
sign(D[t])  →  convolve with K = [+0.5, −0.5]  (spec eq. 6)
```

| Result | Signal | Action |
|--------|--------|--------|
| cross > +0.5 | ▲ **BUY** — Golden Cross | HIGH crossed above LOW → buy all BTC, pay 3% fee |
| cross < −0.5 | ▼ **SELL** — Death Cross | HIGH crossed below LOW → sell all BTC, pay 3% fee |
| otherwise | ◆ **HOLD** | No action |

At end of price series: remaining BTC is force-sold at the final price.

---

## Layer 3 — Optimisation

### Fitness / Evaluation Function (`bot/backtest.py`)

Back-test on the **training series only** (deterministic and repeatable):

| Rule | Detail |
|------|--------|
| Starting capital | **$1,000 USD**, 0 BTC |
| Buy signal (holding cash) | Buy all BTC at current price, pay **3% fee** |
| Sell signal (holding BTC) | Sell all BTC for cash, pay **3% fee** |
| End of series | Force-sell remaining BTC at final price |
| **Fitness** | **Final USD balance** (higher = better) |

### Algorithms

| Algorithm | Owner | Type | Key parameters |
|-----------|-------|------|----------------|
| **PSO** — Particle Swarm Optimisation | QiMing | Population-based | inertia w, cognitive c1, social c2, n_particles |
| **DE** — Differential Evolution | Janelle | Population-based | mutation F, crossover CR, population_size |
| **Random Search** | (shared) | Single-state baseline | max_evals (matched to PSO/DE budget) |

All three are compared on the **same total evaluation budget** for a fair comparison:
```
eval_budget = population_size × (max_iter + 1)
```

Best θ* from training is evaluated **once** on the 2020+ held-out test set.

---

## Design Trade-offs

| Dimension | Low end | High end |
|-----------|---------|----------|
| Window size N | Responsive, noisy, more trades, higher fee cost | Smooth, lagging, fewer trades |
| Dimensionality | Faster search, less expressive | Richer hypothesis space, harder to optimise |
| Population size | Faster per generation, risk of local optima | Better exploration, more evaluations |
| Evaluation budget | Faster runs, less convergence | Better solutions, higher compute cost |

The primary goal is understanding how algorithm choice and parameterisation interact with these trade-offs — not simply maximising the fitness score.

---

## Rules of Engagement Compliance

| Requirement | Status |
|-------------|--------|
| All bot code written by team | ✓ filters, signals, backtest, PSO, DE all implemented by team |
| No external bot frameworks | ✓ no Freqtrade, no ccxt strategy code |
| No ML / neural networks | ✓ WMA crossover rule-based signals only |
| No external optimisation libraries | ✓ PSO (QiMing) and DE (Janelle) implemented from scratch |
| Paper-sourced code acknowledged | ✓ cited in report and presentation |
| Training / test split respected | ✓ `data/test.npy` used only in `main.ipynb` §10 |
