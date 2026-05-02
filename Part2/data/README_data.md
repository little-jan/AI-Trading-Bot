# Data Setup

## Dataset

**Bitcoin Historical Data** from Kaggle:
https://www.kaggle.com/datasets/mczielinski/bitcoin-historical-data

The dataset contains BTC/USD OHLCV data at 1-minute, 1-hour, and daily granularity (2014–2022).

## Download Steps

1. Log in to Kaggle (free account required)
2. Download the dataset and extract the ZIP
3. Place the CSV file(s) you want to use in this `Part2/data/` folder

Recommended files:

| File | Rows | Use |
|------|------|-----|
| `btcusd_1-min_data.csv` | ~3.6M | Minute-level (high cost, fine-grained) |
| `btcusd_1h_data.csv` | ~60k | Hourly — good balance of detail and speed |
| `btcusd_1d_data.csv` | ~2652 | Daily — fastest to optimise |

## Expected CSV Format

The loader in `main.ipynb` expects either:

**Format A** (Kaggle default — Unix timestamp):
```
Timestamp,Open,High,Low,Close,Volume_(BTC),Volume_(Currency),Weighted_Price
1325317920,4.39,4.39,4.39,4.39,0.455,2.0,...
```

**Format B** (date string):
```
Date,Open,High,Low,Close,Volume
2014-01-01,770.44,829.9,770.44,771.44,...
```

The notebook auto-detects the format and extracts the `Close` column.

## Train / Test Split

| Split | Date range | Purpose |
|-------|-----------|---------|
| **Train** | Before 2020-01-01 | Optimisation (repeated evaluations) |
| **Test**  | 2020-01-01 onwards | Final evaluation — **do not touch until the very end** |

> The test set must never be used during development or optimisation.
> It is reserved for the final result reported in the paper/presentation.

## Recommended Starting Point

Use `btcusd_1d_data.csv` (daily) for initial development — it runs fast and is easy to visualise.
Switch to hourly data for the final experiments if compute allows.
