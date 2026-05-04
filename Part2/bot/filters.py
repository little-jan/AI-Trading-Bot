"""
WMA filter implementations  (Owner: Zaya)
==========================================
Implement the three filter kernels and the convolution pipeline
exactly as described in the project spec (Section 2.1).

All filters share the same interface:
    wma(P, N, kernel)  ->  filtered signal, same length as P

Spec equations to implement:
    eq.2  SMA kernel  (boxcar)
    eq.4  LMA kernel  (triangle)
    eq.5  EMA kernel  (exponential)
    eq.3  convolution via  np.convolve(pad(P, N), kernel, 'valid')
"""
import numpy as np


def pad(P, N):
    """
    Extend price series P with N-1 mirror-flipped values at the left edge
    so that the convolution window is fully filled at t=0.

    Spec note: "we will 'flip' the first part of the sequence over (rotate
    it 180 degrees), so that if the series is rising from p0, it will also
    be rising into p0."

    Returns array of length (N-1) + len(P).
    """

    first_points = P[1:N]
    reflected_points = 2 * P[0] - first_points[::-1]
    return np.concatenate((reflected_points,P))

    raise NotImplementedError


def wma(P, N, kernel):
    """
    Apply a WMA filter to price series P using the given kernel.
    Uses pad() to handle the left-edge condition.
    Returns a series the same length as P.

    Spec eq.3:  signal = P * K  (convolution)
    """

    padded_P = pad(P, N)
    return np.convolve(padded_P, kernel, 'valid')

    raise NotImplementedError


def sma_kernel(N):
    """
    Simple Moving Average kernel — flat boxcar.

    Spec eq.2:
        K = (1/N)  for k in [0, N)

    Returns 1-D numpy array of length N summing to 1.
    """

    return np.ones(N)/N

    raise NotImplementedError


def lma_kernel(N):
    """
    Linear-Weighted Moving Average kernel — triangle.

    Spec eq.4:
        K = (2 / (N+1)) * (1 - k/N)  for k in [0, N)

    k=0 is the most recent point (highest weight).
    Returns 1-D numpy array of length N summing to 1.
    """

    k = np.arange(N)
    K = (2 / (N+1))*(1 - k/N)
    return K

    raise NotImplementedError


def ema_kernel(N, alpha):
    """
    Exponential Moving Average kernel — exponential decay.

    Spec eq.5:
        K = alpha * (1 - alpha)^k  for k in [0, N),  then normalise.

    alpha in (0, 1): higher alpha = more weight on the most recent point.
    The truncated window is normalised so weights sum to 1.
    Returns 1-D numpy array of length N.
    """

    k = np.arange(N)
    K = alpha * (1 - alpha)**k
    return K/K.sum()

    raise NotImplementedError
