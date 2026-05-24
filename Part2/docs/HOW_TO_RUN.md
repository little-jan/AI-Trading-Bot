# How to Run the CITS4404 Trading Bot

**Team:** Jacob · Janelle · QiMing · Zaya  
**Unit:** CITS4404 Artificial Intelligence and Adaptive Systems — UWA

---

## Quick Start (TL;DR)

```bash
# 1. Install dependencies
pip install numpy pandas matplotlib jupyter yfinance

# 2. From the Part2/ directory — fetch data
python jacob_data.py

# 3. Run optimisers
python janelle_de.py
python qiming_pso.py
python jacob_ga.py

# 4. Open the main notebook
jupyter notebook main.ipynb
# Run all cells top to bottom

# 5. (Optional) Multi-seed statistical runs
python utils/multi_seed.py
```

---

## Prerequisites

| Requirement | Version |
|-------------|---------|
| Python | 3.9+ |
| pip packages | `numpy`, `pandas`, `matplotlib`, `jupyter`, `yfinance` |

Install everything at once:

```bash
pip install numpy pandas matplotlib jupyter yfinance
```

---

## Project Structure

```
cits4404-trading-bot/
├── Part2/                        ← All code lives here
│   ├── bot/
│   │   ├── filters.py            ← WMA filters (SMA, LMA, EMA)
│   │   ├── signals.py            ← Composite signal builder + crossover detector
│   │   └── backtest.py           ← Simulation engine + fitness function
│   ├── optimizers/
│   │   ├── pso.py                ← Particle Swarm Optimisation (QiMing)
│   │   ├── de.py                 ← Differential Evolution (Janelle)
│   │   ├── ga.py                 ← Genetic Algorithm (Jacob)
│   │   └── random_search.py      ← Baseline random search
│   ├── data/                     ← Auto-created by jacob_data.py
│   │   ├── train.npy             ← BTC close prices (Sep 2014 – Dec 2019)
│   │   ├── test.npy              ← BTC close prices (Jan 2020 – Dec 2022)
│   │   ├── train_dates.npy
│   │   └── test_dates.npy
│   ├── results/                  ← Auto-created: plots, CSVs, best thetas
│   ├── jacob_data.py             ← Step 1: downloads and saves data
│   ├── janelle_de.py             ← Step 2a: tunes + runs DE
│   ├── qiming_pso.py             ← Step 2b: tunes + runs PSO
│   ├── jacob_ga.py               ← Step 2c: tunes + runs GA
│   └── main.ipynb                ← Step 3: integrates everything, plots, test set
```

---

## Step-by-Step Guide

### Step 1 — Fetch Bitcoin Data

Run from inside the `Part2/` directory:

```bash
cd Part2
python jacob_data.py
```

This downloads BTC-USD daily prices from Yahoo Finance (2014–2022) and saves:

| File | Description |
|------|-------------|
| `data/train.npy` | Pre-2020 close prices (1,932 days) — used for optimisation |
| `data/test.npy` | 2020–2022 close prices (1,095 days) — held out for final eval |
| `data/train_dates.npy` | Date strings aligned with training prices |
| `data/test_dates.npy` | Date strings aligned with test prices |
| `results/price_series.png` | Price chart (linear + log scale) |

> No manual download required. Requires an internet connection.

---

### Step 2 — Run the Optimisers

All three scripts must be run from the `Part2/` directory. They can be run in any order after Step 1.

#### 2a. Differential Evolution (DE)

```bash
python janelle_de.py
```

Tunes `F` (mutation), `CR` (crossover), and `population_size`. Saves:
- `results/de_best_theta_14D.npy` — best 14-D parameter vector
- `results/de_best_fitness.txt` — corresponding fitness
- `results/de_results.csv` — ranked hyperparameter table

#### 2b. Particle Swarm Optimisation (PSO)

```bash
python qiming_pso.py
```

Tunes `w` (inertia), `c1` (cognitive), `c2` (social), and `n_particles`. Saves:
- `results/pso_best_theta_14D.npy`
- `results/pso_best_fitness.txt`
- `results/pso_results.csv`

#### 2c. Genetic Algorithm (GA)

```bash
python jacob_ga.py
```

Saves:
- `results/ga_best_theta_14D.npy`
- `results/ga_best_fitness.txt`
- `results/ga_results.csv`

> **Fixed settings across all algorithms:** `SEED=42`, `MAX_ITER=100`, `population_size=30`  
> This gives each algorithm the same evaluation budget: `30 × (100 + 1) = 3,030` evaluations.

---

### Step 3 — Run the Main Notebook

```bash
jupyter notebook main.ipynb
```

Open in your browser and **run all cells from top to bottom**. The notebook:

| Section | What it does |
|---------|-------------|
| §0 Imports | Loads all modules |
| §1 Load Data | Reads `.npy` files, prints dataset stats |
| §2 WMA Filter Demo | Plots SMA / LMA / EMA on training data |
| §3 Signal & Backtest Demo | Runs a manual theta to verify the bot works |
| §4 Optimisation Setup | Defines shared fitness function and eval budget |
| §5 Run PSO | Runs PSO, saves best theta |
| §6 Run DE | Runs DE, saves best theta |
| §7 Run GA | Runs GA, saves best theta |
| §8 Run Random Search | Runs baseline for comparison |
| §9 Convergence Plot | All four algorithms on the same axes |
| §10 Inspect Theta | Decodes best parameters into human-readable form |
| §11 **Test Set Evaluation** | **Run once only** — final held-out test |
| §12 Summary Table | Saves `results/summary_14D.csv` |

> **Important:** Section 11 (test set) has a guard flag `TEST_SET_UNLOCKED = True`.  
> Only evaluate the test set once, at the very end, after all tuning is complete.

---

## Dimension Variants

There are three notebook variants for different parameter space sizes:

| Notebook | Dimension | Description |
|----------|-----------|-------------|
| `main.ipynb` | 14-D | Standard — HIGH and LOW composite signals |
| `main-7D.ipynb` | 7-D | Simplified — one composite signal vs raw price |
| `main-21D.ipynb` | 21-D | Extended — adds a third SMOOTHER signal |

The 14-D variant is the primary one used for the report. All three share the same `bot/` and `optimizers/` modules.

---

## How the Bot Works

```
BTC Price Series (OHLCV)
        │
        ▼
┌─────────────────────────────────┐
│  Layer 1: WMA Filters           │
│  SMA / LMA / EMA on price       │
└─────────────────────────────────┘
        │
        ▼
┌─────────────────────────────────┐
│  Layer 2: Composite Signals     │
│  HIGH = weighted(SMA,LMA,EMA)   │
│  LOW  = weighted(SMA,LMA,EMA)   │
│  → BUY when HIGH crosses LOW ↑  │
│  → SELL when HIGH crosses LOW ↓ │
└─────────────────────────────────┘
        │
        ▼
┌─────────────────────────────────┐
│  Layer 3: Optimisation          │
│  PSO / DE / GA tune 14 params   │
│  Fitness = final USD balance    │
│  Starting capital: $1,000       │
│  Fee: 3% per trade              │
└─────────────────────────────────┘
```

The 14-D parameter vector `θ` controls the window sizes, weights, and EMA decay rates for both the HIGH (fast) and LOW (slow) composite signals.

---

## Expected Results (14-D, seed=42)

| Algorithm | Train Fitness | Test Fitness | Trades (test) |
|-----------|--------------|--------------|---------------|
| Buy-and-Hold | $14,800 | $2,170 | 1 |
| PSO | $61,550 | $3,145 | 4 |
| DE | $53,753 | **$3,542** | 4 |
| GA | $64,057 | $3,132 | 8 |
| Random Search | $53,761 | $3,358 | 6 |

All algorithms beat buy-and-hold on the unseen 2020–2022 test set.

---

## Troubleshooting

**`ModuleNotFoundError: No module named 'yfinance'`**
```bash
pip install yfinance
```

**`FileNotFoundError: data/train.npy not found`**  
Run `python jacob_data.py` from the `Part2/` directory first.

**`FileNotFoundError: results/pso_best_theta_14D.npy not found`**  
Run the optimiser scripts (Step 2) before opening the notebook.  
Alternatively, the notebook will re-run the optimisers from scratch if the files are missing.

**Notebook cells run out of order**  
Always restart the kernel and run all cells from top to bottom (Kernel → Restart & Run All).

**yfinance download returns empty DataFrame**  
Check your internet connection. Yahoo Finance occasionally throttles requests — wait a minute and retry.

---

### Step 4 — Multi-Seed Statistical Runs (Optional but recommended for report)

Run from the `Part2/` directory after Step 1 is complete (data must exist):

```bash
python utils/multi_seed.py
```

This repeats all four algorithms (PSO, DE, GA, RS) across **10 independent seeds** for each of the three parameter-space dimensions (7-D, 14-D, 21-D), then produces mean ± std convergence plots.

**Settings used** (hardcoded in the script, using best hyperparams from tuning):

| Setting | Value |
|---------|-------|
| Seeds per algorithm | 10 (seeds 0–9) |
| Dimensions tested | 7-D, 14-D, 21-D |
| Population size | 30 |
| Max iterations | 100 |
| PSO | w=0.7, c1=1.5, c2=2.0 |
| DE | F=0.4, CR=0.9 |
| GA | cx_prob=0.9, mut_prob=0.1 |

**Outputs** (one set per dimension):

| File | Description |
|------|-------------|
| `results/convergence_ci_7D.png` | Convergence curves with ± std shaded band |
| `results/convergence_ci_14D.png` | |
| `results/convergence_ci_21D.png` | |
| `results/multiseed_summary_7D.csv` | Mean ± std train/test fitness per algorithm |
| `results/multiseed_summary_14D.csv` | |
| `results/multiseed_summary_21D.csv` | |

> This script is slow — it runs `4 algorithms × 10 seeds × 3 dims = 120` full optimisation runs.  
> Expect ~10–20 minutes depending on your machine.
