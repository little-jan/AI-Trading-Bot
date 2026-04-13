# CITS4404 – AI Trading Bot

**Team members:** Jacob · Janelle · QiMing · Zaya  
**Unit:** CITS4404 Artificial Intelligence and Adaptive Systems  
**University of Western Australia**

---

## Project structure

```
cits4404-trading-bot/
│
├── Part1/                        # Literature review — nature-inspired algorithms
│   ├── Zaya/
│   │   └── part1-Zaya.md         # PSO synopsis (Zaya)
│   ├── Jacob/
│   │   └── part1-Jacob.md        # GA synopsis (Jacob)
│   ├── Janelle/
│   │   └── part1-Janelle.md      # DE synopsis (Janelle)
│   ├── QiMing/
│   │   └── part1-QiMing.md       # IGWO synopsis (QiMing)
│   └── part1-combined.md         # Combined report with comparison section
│
├── Part2/                        # Trading bot implementation
│   ├── data/
│   │   └── README_data.md        # Instructions for downloading Kaggle dataset
│   ├── bot/
│   │   ├── filters.py            # WMA filter implementations (SMA, LMA, EMA)
│   │   ├── signals.py            # Composite signal builder and crossover detector
│   │   └── backtest.py           # Back-test evaluator (fitness function)
│   ├── optimizers/
│   │   ├── pso.py                # Particle Swarm Optimisation
│   │   ├── de.py                 # Differential Evolution
│   │   └── random_search.py      # Baseline: random search
│   ├── results/                  # Saved results, plots, convergence curves
│   └── main.ipynb                # Main notebook — runs experiments end-to-end
│
└── README.md
```

## Deadlines

| Deliverable | Due |
|---|---|
| Part 1 — Algorithm synopses | Friday 24 April, 11:59pm AWST |
| Part 2 — Video + Report + Code | Sunday 25 May, 11:59pm AWST |

## Setup

```bash
pip install numpy pandas matplotlib jupyter
```

Download the Bitcoin Historical Dataset from Kaggle and place the daily CSV file at:
`Part2/data/btcusd_1-min_data.csv` (or daily equivalent)

See `Part2/data/README_data.md` for full instructions.

## Running the experiments

Open `Part2/main.ipynb` in Jupyter and run cells top to bottom.
Training uses pre-2020 data; the final test cell runs on 2020+ data only.
