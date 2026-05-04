"""
Back-testing engine and fitness function  (Owner: Zaya)
========================================================
Implement the trading simulation exactly as specified in
Section 3 "Evaluation of Bots" of the project spec.

Trading rules:
  - Start: $1,000 USD, 0 BTC
  - BUY  signal while holding cash  -> buy all BTC at P[t], pay fee
  - SELL signal while holding BTC   -> sell all BTC for cash, pay fee
  - End of series                   -> force-sell any remaining BTC
  - Fee: 3% per transaction
  - Fitness = final USD balance  (higher is better)
"""
import numpy as np
from .signals import build_signals

FEE        = 0.03
START_CASH = 1000.0


def backtest(P, signals, start_cash=START_CASH, fee=FEE):
    """
    Simulate trading on price series P driven by pre-computed signals.

    Parameters
    ----------
    P       : 1-D array of close prices (length M)
    signals : 1-D array of +1 (buy), -1 (sell), 0 (hold), same length as P
    start_cash : starting USD balance
    fee        : fractional fee per transaction  (0.03 = 3%)

    Returns
    -------
    final_cash : float  — USD balance at end of simulation
    trade_log  : list of (t, action, price, amount) tuples
    """

    cash = start_cash
    btc = 0.0
    trade_log = []

    for t in range(len(P)):
        price = P[t]
        sig = signals[t]

        if sig == 1 and cash > 0:
            btc = cash * (1 - fee) / price
            trade_log.append((t, 'BUY', price, btc))
            cash = 0.0

        elif sig == -1 and btc > 0:
            cash = btc * price * (1 - fee)
            trade_log.append((t, 'SELL', price, cash))
            btc = 0.0

    if btc > 0:
        final_price = P[-1]
        cash = btc * final_price * (1 - fee)
        trade_log.append((len(P) - 1, 'FORCE_SELL', final_price, cash))
        btc = 0.0

    return cash, trade_log

    #
    # Pseudocode:
    #   cash = start_cash,  btc = 0,  holding = 'cash'
    #   for each (price, signal) in zip(P, signals):
    #       if signal == +1 and holding == 'cash':   BUY
    #           btc  = cash * (1 - fee) / price
    #           cash = 0
    #       if signal == -1 and holding == 'btc':    SELL
    #           cash = btc * price * (1 - fee)
    #           btc  = 0
    #   end: if still holding btc -> force-sell at P[-1]
    #   return cash, trade_log
    raise NotImplementedError


def fitness(P, theta):
    """
    Fitness function for the optimisers.
    Builds signals from theta, runs backtest on P, returns final USD balance.

    Parameters
    ----------
    P     : 1-D numpy array of close prices (training series)
    theta : 14-D parameter vector

    Returns
    -------
    float : final USD balance  (higher = better)
    """

    signals = build_signals(P, theta)
    final_cash, trade_log = backtest(P, signals)
    return final_cash

    raise NotImplementedError


def buy_and_hold(P, start_cash=START_CASH, fee=FEE):
    """
    Baseline: buy once at P[0], sell once at P[-1].
    Used to benchmark optimised bots against a naive strategy.
    """

    btc = start_cash * (1 - fee) / P[0]
    final_cash = btc * P[-1] * (1 - fee)
    return final_cash

    raise NotImplementedError
