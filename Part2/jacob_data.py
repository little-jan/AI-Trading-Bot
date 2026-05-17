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
import yfinance as yf
import pandas as pd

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
    df = yf.download(TICKER, start=START_DATE, end=END_DATE, interval=INTERVAL, auto_adjust=True, progress=False)
    if df.empty:
        print("Download Empty: Returning None")
        return None
    df.columns = df.columns.droplevel(1)
    df = df.dropna()
    df = df[['Close']]
    df.reset_index()
    return df

def validate(df):
    """
    Print a summary of the loaded DataFrame:
      - number of rows
      - date range (min -> max)
      - price range (min -> max)
      - number of NaN close prices (warn if any)
    """
    print('DataFrame summary:')
    print('Rows: ' + str(df.shape[0]))
    print('DateRange: ' + str(df.index.min().date()) + ' -> ' + str(df.index.max().date()))
    print('PriceRange: ' + str(df['Close'].min()) + ' -> ' + str(df['Close'].max()))
    print('NaN Close Prices: ' + str(df['Close'].isna().sum()))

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
    train = df[df.index < SPLIT_DATE]
    test = df[df.index >= SPLIT_DATE]

    print('Training RowCount: ' + str(train.shape[0]))
    print('Training DateRange: '  + str(train.index.min().date()) + ' -> ' + str(train.index.max().date()))
    print('Testing RowCount: ' + str(test.shape[0]))
    print('Testing DateRange: '  + str(test.index.min().date()) + ' -> ' + str(test.index.max().date())) 

    #ensure types are correct
    P_train = train["Close"].astype(np.float64).to_numpy()
    P_test = test['Close'].astype(np.float64).to_numpy()
    dates_train = train.index.strftime('%Y-%m-%d').to_numpy()
    dates_test = test.index.strftime('%Y-%m-%d').to_numpy()

    #save files
    np.save('data/train.npy', P_train)
    np.save('data/test.npy', P_test)
    np.save('data/train_dates.npy', dates_train)
    np.save('data/test_dates.npy', dates_test)
    return P_train, P_test, dates_train, dates_test

def plot_series(P_train, P_test, dates_train, dates_test):
    """
    Plot two subplots:
      Top:    linear-scale price series, train vs test, with split marker
      Bottom: log-scale version (shows early BTC price action clearly)

    Save to results/price_series.png.
    """
    #convert strings to dates
    dates_train = pd.to_datetime(dates_train)
    dates_test = pd.to_datetime(dates_test)
    split = pd.to_datetime(SPLIT_DATE)

    fig, axes = plt.subplots(2, 1)
    # plt.subplots_adjust(hspace=0.25) 
    #plot linear subplot
    axes[0].set_title("BTC/USD - Full Series") 
    axes[0].set_ylabel("USD") 
    axes[0].plot(dates_train, P_train, color ="blue") 
    axes[0].plot(dates_test, P_test, color ="orange") 
    axes[0].axvline(x = split, color = 'r', linestyle = 'dotted', label = 'Split (2020-01-01)')
    axes[0].legend(loc='upper right', fontsize=6)
    #plot logarithmic subplot
    axes[1].set_title("BTC/USD - Log Scale") 
    axes[1].set_yscale("log")
    axes[1].set_ylabel("USD (Log)") 
    axes[1].plot(dates_train, P_train, color = "blue", label = 'Training data') 
    axes[1].plot(dates_test, P_test, color = "orange", label = 'Testing data')
    axes[1].axvline(x = split, color = 'r', linestyle = 'dotted')
    axes[1].legend(loc='upper right', fontsize=6)

    fig.autofmt_xdate()
    fig.savefig("results/price_series.png")
    plt.close()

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
    print(" Jacob    -> python jacob_ga.py")
