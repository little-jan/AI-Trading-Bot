# CITS4404 Part 2 — AI Trading Bot: Experiments & Results

**Team:** Jacob · Janelle · QiMing · Zaya  
**Date:** May 2026

---

## 1. Overview

This report documents the design, implementation, and experimental results of a nature-inspired trading bot applied to Bitcoin/USD daily price data. The bot uses a three-layer architecture:

- **Layer 1** — WMA filters (SMA, LMA, EMA) smooth the raw OHLCV price series
- **Layer 2** — Composite HIGH/LOW signals and golden/death cross crossover detection produce BUY/SELL/HOLD decisions
- **Layer 3** — Population-based optimisers (PSO, DE, Random Search) tune the parameter vector θ via back-testing on training data

All components are implemented from scratch. No external bot frameworks, ML libraries, or third-party optimisation libraries were used.

---

## 2. Data

Bitcoin/USD daily closing prices fetched via `yfinance` (Yahoo Finance).

| Split | Date range | Rows | Price range |
|---|---|---|---|
| **Training** | Sep 2014 – Dec 2019 | 1,932 days | $178 – $19,497 |
| **Test** | Jan 2020 – Dec 2022 | 1,095 days | $4,971 – $67,567 |

The test set was held out entirely during development and used only for final evaluation. The training/test split at 2020-01-01 was chosen to ensure the test period covers a full bull-bear-bull cycle (COVID crash, 2021 ATH, 2022 bear market).

**Buy-and-hold baseline** (starting capital $1,000):

| Set | Final USD |
|---|---|
| Training (2014–2019) | $14,799.81 |
| Test (2020–2022) | $2,169.58 |

---

## 3. Bot Architecture

### 3.1 WMA Filters (Layer 1)

Three filter types implemented as discrete convolutions over a mirror-padded price series:

| Filter | Kernel | Characteristic |
|---|---|---|
| **SMA** | Flat: `K = 1/N` | Equal weight; maximum smoothing |
| **LMA** | Linear decay: `K ∝ (1 − k/N)` | Gradual decay; more responsive than SMA |
| **EMA** | Exponential: `K = α(1−α)^k` normalised | Most responsive; controlled by decay α |

### 3.2 Composite Signal and Crossover (Layer 2)

Each of the HIGH (fast) and LOW (slow) signals is a weighted mixture of filter types:

```
HIGH = (w1·SMA(d1) + w2·LMA(d2) + w3·EMA(d3, α)) / (w1+w2+w3)
LOW  = (w4·SMA(d4) + w5·LMA(d5) + w6·EMA(d6, β)) / (w4+w5+w6)
```

Crossover detection:
- HIGH crosses above LOW → **BUY** (golden cross)
- HIGH crosses below LOW → **SELL** (death cross)
- Otherwise → **HOLD**

Trading rules: buy/sell entire position at current price, 3% fee per transaction, force-sell remaining BTC at end of series.

### 3.3 Parameter Vector θ

Two dimensionalities were explored in experiments:

**14-D** (3 filters per signal, 1 EMA decay each):
```
θ = [w1, w2, w3, d1, d2, d3, α,        ← HIGH (7 params)
     w4, w5, w6, d4, d5, d6, β]        ← LOW  (7 params)
```

**20-D** (4 filters per signal, adds a 2nd EMA with its own window + decay):
```
θ = [w1, w2, w3, w4, d1, d2, d3, d4, α1, α2,   ← HIGH (10 params)
     w5, w6, w7, w8, d5, d6, d7, d8, β1, β2]   ← LOW  (10 params)
```
![alt text](image.png)

Window bounds are asymmetric by design — HIGH windows `(2–80 days)` enforce a fast signal; LOW windows `(10–300 days)` enforce a slow signal.

---

## 4. Optimisation Algorithms (Layer 3)

All three algorithms were given the **same evaluation budget** for a fair comparison:

```
eval_budget = population_size × (max_iter + 1) = 30 × 101 = 3,030
```

| Algorithm | Type | Key hyperparameters | Owner |
|---|---|---|---|
| **PSO** | Particle Swarm Optimisation | inertia w, cognitive c1, social c2, n_particles | QiMing |
| **DE** | Differential Evolution | mutation factor F, crossover rate CR, population_size | Janelle |
| **Random Search** | Uniform random baseline | max_evals = 3,030 | shared |

**Fitness function:** final USD balance after back-testing θ on the training series (starting capital $1,000). Higher is better.

---

## 5. Hyperparameter Grid Search

### 5.1 DE — 36 Configurations (F × CR × population_size)

Full grid: F ∈ {0.4, 0.6, 0.8, 1.0} × CR ∈ {0.5, 0.7, 0.9} × pop ∈ {20, 30, 50}

Top 10 results (20-D, training fitness):

| Rank | F | CR | Pop | Train Fitness | Evals |
|---|---|---|---|---|---|
| 1 | **0.4** | **0.9** | 30 | **$64,543** | 3,030 |
| 2 | 0.4 | 0.7 | 20 | $63,982 | 2,020 |
| 3 | 0.4 | 0.9 | 20 | $62,546 | 2,020 |
| 4 | 0.4 | 0.9 | 50 | $61,971 | 5,050 |
| 5 | 0.6 | 0.9 | 50 | $61,750 | 5,050 |
| 6 | 0.8 | 0.5 | 30 | $59,953 | 3,030 |
| 7 | 0.4 | 0.5 | 30 | $59,072 | 3,030 |
| 8 | 0.6 | 0.7 | 30 | $59,008 | 3,030 |
| 9 | 0.6 | 0.9 | 30 | $58,947 | 3,030 |
| 10 | 0.4 | 0.5 | 50 | $58,701 | 5,050 |
| ... | | | | | |
| 36 | 1.0 | 0.7 | 20 | $51,142 | 2,020 |

**Key findings:**
- **F=0.4 dominated** — the top 4 configurations all used the lowest mutation factor. High mutation (F=1.0) consistently ranked last, suggesting the fitness landscape rewards fine-grained exploitation over aggressive exploration.
- **CR=0.9 preferred** — higher crossover rates produced better results, meaning more genes from the mutant vector were beneficial.
- **Population size had little effect** — pop=20 and pop=30 performed similarly at equal eval budget, suggesting the landscape is not highly multimodal for this problem.

### 5.2 PSO — 16 Configurations (w × c1 × c2 × n_particles)

Full grid: w ∈ {0.5, 0.7} × c1 ∈ {1.5, 2.0} × c2 ∈ {1.5, 2.0} × n ∈ {20, 30}

| Rank | w | c1 | c2 | n_particles | Train Fitness | Evals |
|---|---|---|---|---|---|---|
| 1 | **0.7** | **1.5** | **2.0** | 20 | **$64,878** | 2,020 |
| 2 | 0.7 | 1.5 | 1.5 | 20 | $63,648 | 2,020 |
| 3 | 0.5 | 2.0 | 1.5 | 30 | $63,431 | 3,030 |
| 4 | 0.5 | 2.0 | 2.0 | 30 | $63,282 | 3,030 |
| 5 | 0.5 | 1.5 | 1.5 | 30 | $62,668 | 3,030 |
| 6 | 0.7 | 1.5 | 1.5 | 30 | $62,459 | 3,030 |
| 7 | 0.5 | 1.5 | 2.0 | 20 | $62,276 | 2,020 |
| 8 | 0.7 | 2.0 | 1.5 | 30 | $62,224 | 3,030 |
| ... | | | | | | |
| 16 | 0.7 | 1.5 | 2.0 | 30 | $58,979 | 3,030 |

**Key findings:**
- **Higher inertia (w=0.7) outperformed w=0.5** in most cases — particles benefit from carrying momentum and exploring further before converging.
- **Stronger social coefficient (c2=2.0 > c1=1.5)** benefited the best config — pulling particles toward the global best more strongly than their personal history improved convergence.
- **Smaller swarms (n=20) matched larger ones (n=30)** within the same eval budget, because more iterations compensate for fewer particles.

---

## 6. Main Experiment Results (20-D, Fixed Parameters)

The main notebook ran each algorithm with a single fixed configuration at equal budget (3,030 evals):

| Algorithm | Parameters used | Train fitness | Test fitness | Test trades |
|---|---|---|---|---|
| **PSO** | w=0.7, c1=1.5, c2=1.5, n=30 | $62,459 | **$2,531** | 6 |
| **DE** | F=0.8, CR=0.9, pop=30 | $52,939 | **$3,206** | 8 |
| **Random Search** | max_evals=3,030 | $54,353 | $1,419 | 16 |
| **Buy-and-hold** | — | $14,800 | $2,170 | 1 |

**Observations:**
- PSO achieved the highest training fitness but DE generalised better to the test set ($3,206 vs $2,531)
- Random Search matched DE on training but performed worst on test, making 16 trades (high fee cost)
- All optimised bots significantly beat buy-and-hold on training; only DE beat it on the test set

---

## 7. Filter Weight Analysis

### 7.1 PSO Best θ (20-D, w=0.7, c1=1.5, c2=1.5, n=30)

| Signal | SMA | LMA | EMA1 | EMA2 |
|---|---|---|---|---|
| **HIGH** (fast) | 50d · 43.2% | 59d · 19.7% | 60d,α=0.45 · 4.7% | 17d,α=0.51 · 32.4% |
| **LOW** (slow) | 51d · 25.3% | 154d · 37.8% | 232d,β=0.13 · 9.9% | 32d,β=0.59 · 26.9% |

### 7.2 DE Best θ (20-D, F=0.8, CR=0.9, pop=30)

| Signal | SMA | LMA | EMA1 | EMA2 |
|---|---|---|---|---|
| **HIGH** (fast) | 38d · 31.9% | 80d · 31.9% | 80d,α=0.22 · 9.9% | 62d,α=0.23 · 26.4% |
| **LOW** (slow) | 151d · 0.0% | 137d · **99.9%** | 300d,β=0.01 · 0.0% | 10d,β=0.99 · 0.0% |

### 7.3 Interpretation

**PSO findings:**
- HIGH signal spreads weight roughly across SMA and two EMAs — no single filter dominates
- LOW signal leans on LMA (154d, 38%) as its anchor, with meaningful EMA contributions
- Both EMA filters in HIGH have distinct windows (17d vs 60d) and similar decay values, suggesting the second EMA genuinely adds a different timescale

**DE findings:**
- Most striking result: **DE collapsed the LOW signal to pure LMA(137d) at ~100% weight** — all other LOW filters were driven to near-zero. This is a sharp, decisive solution: a single 137-day linear moving average defines the slow trend signal.
- HIGH signal is more evenly distributed across SMA(38d), LMA(80d), and EMA2(62d)
- DE found a simpler, more interpretable solution than PSO

**Shared pattern across both algorithms:**
- LOW windows (32–300d) were much longer than HIGH windows (17–80d) — the asymmetric bounds worked as intended
- Neither algorithm found the 2nd EMA in the LOW signal useful (near-zero weight), suggesting 3 filters is sufficient for the slow signal

---

## 8. Dimensionality Comparison: 14-D vs 20-D

The same fixed parameters were used for both experiments (PSO: w=0.7, c1=1.5, c2=1.5, n=30; DE: F=0.8, CR=0.9, pop=30; same eval budget).

| Algorithm | 14-D Train | 14-D Test | 14-D Trades | 20-D Train | 20-D Test | 20-D Trades |
|---|---|---|---|---|---|---|
| **PSO** | $61,550 | $3,145 | 4 | $62,459 | $2,531 | 6 |
| **DE** | $53,753 | $3,542 | 4 | $52,939 | $3,206 | 8 |
| **RS** | $53,761 | $3,358 | 6 | $54,353 | $1,419 | 16 |
| **Buy-and-hold** | — | $2,170 | 1 | — | $2,170 | 1 |

**Key findings:**

- **PSO: 20-D improved training (+$909) but hurt test (−$614)** — a classic overfitting signature. The swarm found a better-fitting solution for the training period that generalised less well. The larger search space allowed PSO to over-specialise.

- **DE: 20-D slightly hurt both training (−$814) and test (−$336)** — adding more parameters made DE's search harder with the same eval budget. The 14-D space was easier to navigate for DE.

- **RS: 20-D made test performance dramatically worse ($3,358 → $1,419) and increased trades (6 → 16)** — random sampling in a larger space is less effective, producing noisier solutions that trade more frequently and pay more fees.

- **14-D was overall better for generalisation** — both PSO and DE achieved better test fitness in 14-D despite lower or similar training fitness. The extra 6 parameters in 20-D did not improve out-of-sample performance.

---

## 9. Algorithm Comparison Summary

| | PSO | DE | Random Search |
|---|---|---|---|
| **Search mechanism** | Swarm velocity toward personal + global best | Mutation + binomial crossover + greedy selection | Uniform random sampling |
| **Convergence** | Fast early convergence, risk of premature lock-in | Slower, more diverse exploration | Linear, no learning |
| **Best train (20-D)** | $62,459 | $52,939 | $54,353 |
| **Best test (20-D)** | $2,531 | $3,206 | $1,419 |
| **Best train (14-D)** | $61,550 | $53,753 | $53,761 |
| **Best test (14-D)** | $3,145 | $3,542 | $3,358 |
| **Generalisation** | Moderate — overtrained in 20-D | Good — stable across both dims | Poor — more trades = more fees |
| **Hyperparameter sensitivity** | High (w, c1, c2 interact) | Moderate (F dominates) | None |
| **Best hyperparams** | w=0.7, c1=1.5, c2=2.0, n=20 | F=0.4, CR=0.9, pop=30 | — |

PSO and DE both substantially outperformed Random Search, confirming that population-based nature-inspired search is effective for this 14–20 dimensional continuous optimisation problem. DE showed more consistent generalisation; PSO achieved higher peak training fitness but was more susceptible to overfitting.

---

## 10. Conclusions

1. **DE generalises better than PSO** — DE beat buy-and-hold on the test set in both 14-D ($3,542) and 20-D ($3,206), while PSO only beat it in 14-D ($3,145).

2. **Low mutation factor is critical for DE** — F=0.4 ranked #1 in every population size tested. Aggressive mutation (F=1.0) consistently ranked at the bottom, overshooting good solutions.

3. **PSO benefits from moderate inertia and stronger social pull** — w=0.7, c2 > c1 was the best configuration. Particles converge better by following the swarm over individual memory.

4. **14-D outperformed 20-D for generalisation** — the additional 6 parameters did not improve test fitness for any algorithm. More parameters require more evaluations to search effectively.

5. **DE collapsed the LOW signal to a single filter** — the best DE solution used ~100% LMA(137d) for the slow signal, a simple and interpretable result. PSO spread weight more evenly across filters.

6. **Random Search makes too many trades** — with more dimensions, RS found noisy solutions that triggered 16 trades on the test set, incurring heavy 3% fees and finishing last ($1,419).

7. **The fast/slow window asymmetry worked** — all optimised solutions respected the HIGH < LOW window structure. HIGH windows converged to 17–80 days; LOW windows to 32–300 days, validating the design of the parameter bounds.

---

## References

- Kennedy, J. & Eberhart, R. (1995). Particle Swarm Optimization. *Proc. ICNN*, pp. 1942–1948.
- Storn, R. & Price, K. (1997). Differential Evolution — A Simple and Efficient Heuristic for Global Optimization over Continuous Spaces. *J. Global Optimization*, 11(4), 341–359.
- Holland, J. H. (1992). Genetic Algorithms. *Scientific American*, 267(1), 66–73.
