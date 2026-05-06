"""
Composite signal construction and crossover detection  (Owner: Zaya)
=====================================================================
Three dimensionality configurations:

7-D  — HIGH signal only (single composite vs raw price):
    theta = [w1, w2, w3, d1, d2, d3, alpha]
    HIGH  = (w1·SMA(d1) + w2·LMA(d2) + w3·EMA(d3,α)) / (w1+w2+w3)
    Crossover: HIGH vs raw price P

14-D — HIGH + LOW signals:
    theta = [w1, w2, w3, d1, d2, d3, alpha,
             w4, w5, w6, d4, d5, d6, beta]
    HIGH  = (w1·SMA(d1) + w2·LMA(d2) + w3·EMA(d3,α)) / (w1+w2+w3)
    LOW   = (w4·SMA(d4) + w5·LMA(d5) + w6·EMA(d6,β)) / (w4+w5+w6)
    Crossover: HIGH vs LOW

21-D — HIGH + LOW + MACD-style smoother on the difference:
    theta = [w1, w2, w3, d1, d2, d3, alpha,     ← HIGH     (7)
             w4, w5, w6, d4, d5, d6, beta,      ← LOW      (7)
             w7, w8, w9, d7, d8, d9, gamma]     ← smoother (7)
    D        = HIGH - LOW
    Smooth_D = (w7·SMA(d7) + w8·LMA(d8) + w9·EMA(d9,γ)) / (w7+w8+w9)
    Crossover: D vs Smooth_D  (MACD / signal-line style)

Switch between them by changing DIM below.

Spec eq.7  composite signal
Spec eq.6  crossover detection filter  K = [0.5, -0.5]
"""
import numpy as np
from .filters import wma, sma_kernel, lma_kernel, ema_kernel

# ---------------------------------------------------------------------------
# ← CHANGE THIS to switch between 7-D, 14-D, and 21-D
# ---------------------------------------------------------------------------
DIM = 14   # set to 7, 14, or 21
# ---------------------------------------------------------------------------

# ---------------------------------------------------------------------------
# 7-D bounds  (HIGH signal only — 3 filters, 1 EMA decay)
# ---------------------------------------------------------------------------
BOUNDS_7 = [
    (0.001, 5.0),   # w1
    (0.001, 5.0),   # w2
    (0.001, 5.0),   # w3
    (2.0,  80.0),   # d1
    (2.0,  80.0),   # d2
    (2.0,  80.0),   # d3
    (0.01, 0.99),   # alpha
]

# ---------------------------------------------------------------------------
# 14-D bounds  (3 filters per signal, 1 EMA decay each)
# ---------------------------------------------------------------------------
BOUNDS_14 = [
    (0.001, 5.0),   # w1
    (0.001, 5.0),   # w2
    (0.001, 5.0),   # w3
    (2.0,  80.0),   # d1
    (2.0,  80.0),   # d2
    (2.0,  80.0),   # d3
    (0.01, 0.99),   # alpha        ← EMA decay for HIGH
    (0.001, 5.0),   # w4
    (0.001, 5.0),   # w5
    (0.001, 5.0),   # w6
    (10.0, 300.0),  # d4
    (10.0, 300.0),  # d5
    (10.0, 300.0),  # d6
    (0.01, 0.99),   # beta         ← EMA decay for LOW
]

# ---------------------------------------------------------------------------
# 21-D bounds  (14-D + 7-param MACD-style smoother on the difference signal)
# Smoother windows match HIGH bounds (fast) — it tracks D on a short timescale.
# ---------------------------------------------------------------------------
BOUNDS_21 = BOUNDS_14 + [
    (0.001, 5.0),   # w7
    (0.001, 5.0),   # w8
    (0.001, 5.0),   # w9
    (2.0,  80.0),   # d7
    (2.0,  80.0),   # d8
    (2.0,  80.0),   # d9
    (0.01, 0.99),   # gamma        ← EMA decay for smoother
]

_BOUNDS_MAP = {7: BOUNDS_7, 14: BOUNDS_14, 21: BOUNDS_21}
BOUNDS    = _BOUNDS_MAP[DIM]
THETA_DIM = len(BOUNDS)


def decode_theta(theta):
    """
    Unpack theta into a named dict. Auto-detects 7-D, 14-D, or 21-D by length.
    """
    if len(theta) == 7:
        keys = ['w1', 'w2', 'w3', 'd1', 'd2', 'd3', 'alpha']
    elif len(theta) == 14:
        keys = ['w1', 'w2', 'w3', 'd1', 'd2', 'd3', 'alpha',
                'w4', 'w5', 'w6', 'd4', 'd5', 'd6', 'beta']
    elif len(theta) == 21:
        keys = ['w1', 'w2', 'w3', 'd1', 'd2', 'd3', 'alpha',
                'w4', 'w5', 'w6', 'd4', 'd5', 'd6', 'beta',
                'w7', 'w8', 'w9', 'd7', 'd8', 'd9', 'gamma']
    else:
        raise ValueError(f"Unsupported theta length {len(theta)}; expected 7, 14, or 21.")
    return dict(zip(keys, theta))


def composite_signal(P, w1, w2, w3, d1, d2, d3, alpha):
    """
    Build weighted composite WMA signal from series P.

    Spec eq.7:
        signal = (w1·SMA(d1) + w2·LMA(d2) + w3·EMA(d3,alpha)) / (w1+w2+w3)

    Rounds d1/d2/d3 to integers (min 2), clips alpha to (0.01, 0.99).
    Falls back to pure SMA if total weight <= 0.

    Returns array same length as P.
    """
    d1    = int(max(2, np.round(d1)))
    d2    = int(max(2, np.round(d2)))
    d3    = int(max(2, np.round(d3)))
    alpha = np.clip(alpha, 0.01, 0.99)

    total_weight = w1 + w2 + w3
    if total_weight <= 0:
        return wma(P, d1, sma_kernel(d1))

    sma_sig = wma(P, d1, sma_kernel(d1))
    lma_sig = wma(P, d2, lma_kernel(d2))
    ema_sig = wma(P, d3, ema_kernel(d3, alpha))

    return (w1 * sma_sig + w2 * lma_sig + w3 * ema_sig) / total_weight


def crossover_signals(high, low):
    """
    Generate buy (+1), sell (-1), hold (0) signals from two series.

    Spec eq.6:
        D[t]   = high[t] - low[t]
        sign_D = sign(D)
        cross  = convolve(sign_D, K=[0.5, -0.5])   (causal difference)

        cross > 0.5   ->  +1  buy   (golden cross)
        cross < -0.5  ->  -1  sell  (death cross)
        otherwise     ->   0  hold

    Returns array same length as high/low.
    """
    D           = high - low
    sign_D      = np.sign(D)
    padded_sign = np.concatenate(([sign_D[0]], sign_D))
    cross       = np.convolve(padded_sign, [0.5, -0.5], mode='valid')
    signals     = np.zeros_like(cross)
    signals[cross >  0.5] =  1
    signals[cross < -0.5] = -1
    return signals


def build_signals(P, theta):
    """
    Full pipeline: parameter vector -> buy/sell/hold array aligned with P.

    Dispatches on len(theta):
      7-D:  single HIGH composite crossed against raw price P
      14-D: HIGH composite crossed against LOW composite
      21-D: D = HIGH - LOW, then D crossed against its own composite smoother
            (MACD / signal-line style)

    Returns signals array of length len(P).
    """
    p = decode_theta(theta)

    if len(theta) == 7:
        high = composite_signal(P, p['w1'], p['w2'], p['w3'],
                                   p['d1'], p['d2'], p['d3'], p['alpha'])
        return crossover_signals(high, P)

    if len(theta) == 14:
        high = composite_signal(P, p['w1'], p['w2'], p['w3'],
                                   p['d1'], p['d2'], p['d3'], p['alpha'])
        low  = composite_signal(P, p['w4'], p['w5'], p['w6'],
                                   p['d4'], p['d5'], p['d6'], p['beta'])
        return crossover_signals(high, low)

    # 21-D: MACD-style — smooth the difference before crossover detection
    high     = composite_signal(P, p['w1'], p['w2'], p['w3'],
                                   p['d1'], p['d2'], p['d3'], p['alpha'])
    low      = composite_signal(P, p['w4'], p['w5'], p['w6'],
                                   p['d4'], p['d5'], p['d6'], p['beta'])
    D        = high - low
    smooth_D = composite_signal(D, p['w7'], p['w8'], p['w9'],
                                   p['d7'], p['d8'], p['d9'], p['gamma'])
    return crossover_signals(D, smooth_D)
