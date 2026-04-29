"""
JACOB — Data Acquisition & Preprocessing
=========================================
Run this from the Part2/ directory:
    python jacob_data.py

SETUP (one-time install):
    pip install yfinance pandas matplotlib numpy

YOUR TASKS:
  [ ] Implement fetch_yfinance()  — download BTC-USD via yfinance
  [ ] Implement validate()        — print stats and flag issues
  [ ] Implement split_and_save()  — split pre-/post-2020, save .npy files
  [ ] Implement plot_series()     — save price chart to results/

OUTPUT expected (shared with the whole team):
    data/train.npy         <- pre-2020 close prices  (optimisers use this)
    data/test.npy          <- 2020+  close prices    (held-out, final eval only)
    data/train_dates.npy   <- date strings aligned with train prices
    data/test_dates.npy    <- date strings aligned with test prices
    results/price_series.png
"""

import os
import sys
import numpy as np
import matplotlib.pyplot as plt

os.makedirs('results', exist_ok=True)
os.makedirs('data',    exist_ok=True)

# ── CONFIGURATION — edit if needed ───────────────────────────────────────────
TICKER     = 'BTC-USD'       # Yahoo Finance ticker
START_DATE = '2014-01-01'
END_DATE   = '2022-12-31'
SPLIT_DATE = '2020-01-01'    # train < 2020,  test >= 2020
INTERVAL   = '1d'            # '1d' daily  |  '1h' hourly (~730 days only)
# ─────────────────────────────────────────────────────────────────────────────


def fetch_yfinance():
    """
    Download BTC-USD OHLCV history from Yahoo Finance using yfinance.

    Returns a pandas DataFrame with columns ['Date', 'Close'],
    sorted by Date ascending, NaN rows dropped.
    Returns None if download fails.

    Hints:
        import yfinance as yf
        df = yf.download(TICKER, start=START_DATE, end=END_DATE,
                         interval=INTERVAL, auto_adjust=True, progress=False)
        - df.index contains the dates (may have timezone — strip with tz_localize(None))
        - Use df[['Close']] and reset_index()
    """
    # TODO: implement
    raise NotImplementedError


def validate(df):
    """
    Print a summary of the loaded DataFrame:
      - number of rows
      - date range (min -> max)
      - price range (min -> max)
      - number of NaN close prices (warn if any)
    """
    # TODO: implement
    raise NotImplementedError


def split_and_save(df):
    """
    Split df into train (Date < SPLIT_DATE) and test (Date >= SPLIT_DATE).
    Save four numpy files:
        data/train.npy        float64 close prices
        data/test.npy         float64 close prices
        data/train_dates.npy  string dates 'YYYY-MM-DD'
        data/test_dates.npy   string dates 'YYYY-MM-DD'

    Print row counts and date ranges for both splits.
    Returns (P_train, P_test, dates_train, dates_test).
    """
    # TODO: implement
    raise NotImplementedError


def plot_series(P_train, P_test, dates_train, dates_test):
    """
    Plot two subplots:
      Top:    linear-scale price series, train vs test, with split marker
      Bottom: log-scale version (shows early BTC price action clearly)

    Save to results/price_series.png.
    """
    # TODO: implement
    raise NotImplementedError


if __name__ == '__main__':
    print("=== Jacob's Data Script ===\n")

    print("Step 1: Fetching data ...")
    df = fetch_yfinance()
    if df is None:
        print("ERROR: fetch_yfinance() returned None — check your implementation.")
        sys.exit(1)

    print("\nStep 2: Validating ...")
    validate(df)

    print("\nStep 3: Splitting and saving ...")
    P_train, P_test, dates_train, dates_test = split_and_save(df)

    print("\nStep 4: Plotting ...")
    plot_series(P_train, P_test, dates_train, dates_test)

    print("\nDone! Tell the team data is ready:")
    print("  Janelle -> python janelle_de.py")
    print("  QiMing  -> python qiming_pso.py")
