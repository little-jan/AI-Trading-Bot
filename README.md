# CITS4404 – AI Trading Bot

**Team:** Jacob Pranoto · Janelle Lee · Qi Ming Seng · Erdenezaya Batnasan  
**Unit:** CITS4404 Artificial Intelligence and Adaptive Systems  
**University of Western Australia**

---

## Project Structure

```
cits4404-trading-bot/
├── Part1/                        # Literature review — nature-inspired algorithms
│   ├── Zaya/                     # PSO synopsis
│   ├── Jacob/                    # GA synopsis
│   ├── Janelle/                  # DE synopsis
│   ├── QiMing/                   # IGWO synopsis
│   └── part1-combined.md         # Combined report with comparison section
│
└── Part2/
    ├── CITS4404_Group6_TradingBot.ipynb   # Main notebook — run this
    ├── data/                              # BTC-USD price data (pre-loaded)
    ├── results/                           # Generated plots and CSVs
    └── docs/
        └── CITS4404_Group6_Part2_Report.pdf
```

---

## Deadlines

| Deliverable | Due |
|-------------|-----|
| Part 1 — Algorithm synopses | Friday 24 April, 11:59pm AWST |
| Part 2 — Video + Report + Code | Sunday 25 May, 11:59pm AWST |

---

## Requirements

```bash
pip install numpy pandas matplotlib yfinance jupyter
```

Python 3.9+ recommended.

---

## How to Run

Open **`Part2/CITS4404_Group6_TradingBot.ipynb`** in Jupyter and run all cells
top to bottom (Kernel → Restart & Run All).

All code is self-contained in the notebook — no external module imports required.
BTC-USD price data is pre-loaded in `Part2/data/`.

### Runtime

| Mode | Setting | Estimated time |
|------|---------|----------------|
| Default | `SKIP_GRID_SEARCH = True` | ~1–2 min |
| Full rerun | `SKIP_GRID_SEARCH = False` | ~40–50 min |

`SKIP_GRID_SEARCH` is in **Section 4.1**. When `True`, pre-computed
hyperparameters are loaded directly. Set to `False` only to fully reproduce
the Level 1 grid search from scratch.

---

## Key Results (14-D, seed = 42)

| Algorithm | Train | Test | vs Buy-and-Hold | Trades |
|-----------|-------|------|-----------------|--------|
| DE  | $65,920 | $3,525 | +62.5% | 4 |
| PSO | $65,687 | $3,479 | +60.4% | 4 |
| RS  | $53,760 | $3,358 | +54.8% | 6 |
| GA  | $64,056 | $3,132 | +44.4% | 8 |
| Buy-and-hold | $14,799 | $2,169 | baseline | 1 |

Best configuration: **14-D with DE** — all four algorithms beat buy-and-hold
on the held-out 2020–2022 test set.