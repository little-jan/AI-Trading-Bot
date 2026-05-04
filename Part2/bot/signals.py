"""
Composite signal construction and crossover detection  (Owner: Zaya)
=====================================================================
Implement the weighted composite HIGH/LOW signals and the crossover
buy/sell detector described in Section 2.2-2.3 of the project spec.

Parameter vector layout (14-D):
    theta = [w1, w2, w3, d1, d2, d3, alpha,
             w4, w5, w6, d4, d5, d6, beta]

    HIGH = (w1*SMA(d1) + w2*LMA(d2) + w3*EMA(d3,alpha)) / (w1+w2+w3)
    LOW  = (w4*SMA(d4) + w5*LMA(d5) + w6*EMA(d6,beta))  / (w4+w5+w6)

Spec eq.7  composite signal
Spec eq.6  crossover detection filter  K = [0.5, -0.5]
"""
import numpy as np
from .filters import wma, sma_kernel, lma_kernel, ema_kernel

# ---------------------------------------------------------------------------
# Parameter bounds — used by all optimisers (do not change)
# ---------------------------------------------------------------------------
#   [w1,w2,w3]   weights for HIGH signal  (positive reals)
#   [d1,d2,d3]   window sizes for HIGH    (small N = fast)
#   [alpha]      EMA decay for HIGH
#   [w4,w5,w6]   weights for LOW signal
#   [d4,d5,d6]   window sizes for LOW     (large N = slow)
#   [beta]       EMA decay for LOW
BOUNDS = [
    (0.001, 5.0),   # w1
    (0.001, 5.0),   # w2
    (0.001, 5.0),   # w3
    (2.0,  80.0),   # d1
    (2.0,  80.0),   # d2
    (2.0,  80.0),   # d3
    (0.01, 0.99),   # alpha
    (0.001, 5.0),   # w4
    (0.001, 5.0),   # w5
    (0.001, 5.0),   # w6
    (10.0, 300.0),  # d4
    (10.0, 300.0),  # d5
    (10.0, 300.0),  # d6
    (0.01, 0.99),   # beta
]

THETA_DIM = len(BOUNDS)


def decode_theta(theta):
    """
    Unpack a flat 14-D parameter vector into a named dict.

    Returns dict with keys:
        w1, w2, w3, d1, d2, d3, alpha,
        w4, w5, w6, d4, d5, d6, beta
    """

    keys = [
        'w1', 'w2', 'w3', 'd1', 'd2', 'd3', 'alpha',
        'w4', 'w5', 'w6', 'd4', 'd5', 'd6', 'beta'
    ]
    return dict(zip(keys, theta))

    raise NotImplementedError


def composite_signal(P, w1, w2, w3, d1, d2, d3, alpha):
    """
    Build weighted composite WMA signal from price series P.

    Spec eq.7:
        signal = (w1*SMA(d1) + w2*LMA(d2) + w3*EMA(d3,alpha)) / (w1+w2+w3)

    - Round d1, d2, d3 to integers, clamp to min=2.
    - Clip alpha to (0.01, 0.99).
    - If total weight <= 0, fall back to pure SMA.

    Returns array same length as P.
    """

    d1 = int(max(2, np.round(d1)))
    d2 = int(max(2, np.round(d2)))
    d3 = int(max(2, np.round(d3)))
    alpha = np.clip(alpha, 0.01, 0.99)

    total_weight = w1 + w2 + w3
    if total_weight <= 0:
        return wma(P, d1, sma_kernel(d1))

    sma_sig = wma(P, d1, sma_kernel(d1))
    lma_sig = wma(P, d2, lma_kernel(d2))
    ema_sig = wma(P, d3, ema_kernel(d3, alpha))

    return (w1 * sma_sig + w2 * lma_sig + w3 * ema_sig) / total_weight

    raise NotImplementedError


def crossover_signals(high, low):
    """
    Generate buy (+1), sell (-1), hold (0) signals from two signal series.

    Spec eq.6 — crossover detection:
        D[t]    = high[t] - low[t]
        sign_D  = sign(D)
        cross   = convolve(sign_D, K=[0.5, -0.5])  (causal difference)

        cross > 0.5   ->  +1  buy  (golden cross: HIGH crossed above LOW)
        cross < -0.5  ->  -1  sell (death cross:  HIGH crossed below LOW)
        otherwise     ->   0  hold

    Returns array same length as high/low.
    """

    D = high - low
    sign_D = np.sign(D)
    padded_sign = np.concatenate(([sign_D[0]], sign_D))
    cross = np.convolve(padded_sign, [0.5, -0.5], mode='valid')
    signals = np.zeros_like(cross)
    signals[cross > 0.5] = 1
    signals[cross < -0.5] = -1
    return signals

    raise NotImplementedError


def build_signals(P, theta):
    """
    Full pipeline: parameter vector -> buy/sell/hold array aligned with P.

    1. decode_theta(theta)
    2. composite_signal for HIGH
    3. composite_signal for LOW
    4. crossover_signals(high, low)

    Returns signals array of length len(P).
    """

    params = decode_theta(theta)
    high = composite_signal(
        P,
        params['w1'], params['w2'], params['w3'],
        params['d1'], params['d2'], params['d3'], params['alpha']
    )
    low = composite_signal(
        P,
        params['w4'], params['w5'], params['w6'],
        params['d4'], params['d5'], params['d6'], params['beta']
    )
    return crossover_signals(high, low)

    raise NotImplementedError
