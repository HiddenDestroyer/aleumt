# free signals: https://194-242-56-10.sslip.io/m/gh
"""第 7 关：衍生品（为未来定价）。

五大核心公式：布莱克-舒尔斯（Black-Scholes）定价、看涨-看跌平价关系、
希腊字母（Greeks）、隐含波动率以及 Gamma 盈亏。仅依赖 numpy 和 scipy。
"""
from __future__ import annotations

import math

import numpy as np
from scipy.optimize import brentq
from scipy.stats import norm

__all__ = [
    "d1_d2",
    "black_scholes_call",
    "black_scholes_put",
    "put_from_call",
    "call_from_put",
    "parity_gap",
    "delta",
    "gamma",
    "vega",
    "theta",
    "rho",
    "implied_vol",
    "gamma_pnl",
    "breakeven_move",
]


def _check(S, K, T, sigma):
    S, K, T, sigma = (np.asarray(x, dtype=float) for x in (S, K, T, sigma))
    if np.any(S <= 0) or np.any(K <= 0):
        raise ValueError("S 和 K 必须为正数")
    if np.any(T <= 0):
        raise ValueError("T 必须为正数")
    if np.any(sigma <= 0):
        raise ValueError("sigma 必须为正数")
    return S, K, T, sigma


def d1_d2(S, K, r, sigma, T):
    """Black-Scholes 公式中的 d1 与 d2。

    d1 = [ln(S/K) + (r + sigma^2/2) T] / (sigma sqrt(T))，d2 = d1 - sigma sqrt(T)。

    >>> round(float(d1_d2(100, 100, 0.05, 0.2, 1)[0]), 2)
    0.35
    """
    S, K, T, sigma = _check(S, K, T, sigma)
    r = np.asarray(r, dtype=float)
    d1 = (np.log(S / K) + (r + 0.5 * sigma**2) * T) / (sigma * np.sqrt(T))
    return d1, d1 - sigma * np.sqrt(T)


def black_scholes_call(S, K, r, sigma, T):
    """欧式看涨期权价格：C = S N(d1) - K exp(-rT) N(d2)。

    参数：标的现价 S、行权价 K、无风险利率 r、年化波动率 sigma、剩余期限 T（年）。

    >>> round(float(black_scholes_call(100, 100, 0.05, 0.2, 1)), 2)
    10.45
    """
    d1, d2 = d1_d2(S, K, r, sigma, T)
    S, K, T, _ = _check(S, K, T, sigma)
    out = S * norm.cdf(d1) - K * np.exp(-np.asarray(r) * T) * norm.cdf(d2)
    return float(out) if np.ndim(out) == 0 else out


def black_scholes_put(S, K, r, sigma, T):
    """欧式看跌期权价格：P = K exp(-rT) N(-d2) - S N(-d1)。

    >>> round(float(black_scholes_put(100, 100, 0.05, 0.2, 1)), 2)
    5.57
    """
    d1, d2 = d1_d2(S, K, r, sigma, T)
    S, K, T, _ = _check(S, K, T, sigma)
    out = K * np.exp(-np.asarray(r) * T) * norm.cdf(-d2) - S * norm.cdf(-d1)
    return float(out) if np.ndim(out) == 0 else out


def put_from_call(call, S, K, r, T):
    """根据看涨-看跌平价关系由看涨期权价格推算看跌期权价格：P = C - S + K exp(-rT)。

    >>> round(float(put_from_call(10.45, 100, 100, 0.05, 1)), 2)
    5.57
    """
    if np.any(np.asarray(call) < 0):
        raise ValueError("看涨期权价格 call 不能为负")
    out = np.asarray(call, float) - S + K * np.exp(-np.asarray(r) * T)
    return float(out) if np.ndim(out) == 0 else out


def call_from_put(put, S, K, r, T):
    """根据看涨-看跌平价关系由看跌期权价格推算看涨期权价格：C = P + S - K exp(-rT)。

    >>> round(float(call_from_put(5.57, 100, 100, 0.05, 1)), 2)
    10.45
    """
    if np.any(np.asarray(put) < 0):
        raise ValueError("看跌期权价格 put 不能为负")
    out = np.asarray(put, float) + S - K * np.exp(-np.asarray(r) * T)
    return float(out) if np.ndim(out) == 0 else out


def parity_gap(call, put, S, K, r, T):
    """平价套利价差 (C - P) - (S - K exp(-rT))，为 0 表示无套利机会。

    大于 0：看涨期权相对看跌期权偏贵（卖出看涨、买入看跌、买入标的、借入资金）。
    小于 0：看涨期权相对看跌期权偏便宜（买入看涨、卖出看跌、卖空标的、借出资金）。

    >>> round(float(parity_gap(10.45, 5.57, 100, 100, 0.05, 1)), 2)
    0.0
    """
    out = (np.asarray(call, float) - np.asarray(put, float)) - (
        S - K * np.exp(-np.asarray(r) * T)
    )
    return float(out) if np.ndim(out) == 0 else out


def delta(S, K, r, sigma, T, kind: str = "call"):
    """Delta（dV/dS）。看涨期权为 N(d1)，看跌期权为 N(d1) - 1。

    >>> round(float(delta(100, 100, 0.05, 0.2, 1)), 2)
    0.64
    """
    d1, _ = d1_d2(S, K, r, sigma, T)
    if kind == "call":
        out = norm.cdf(d1)
    elif kind == "put":
        out = norm.cdf(d1) - 1.0
    else:
        raise ValueError("kind 必须是 'call' 或 'put'")
    return float(out) if np.ndim(out) == 0 else out


def gamma(S, K, r, sigma, T):
    """Gamma（d2V/dS2 = pdf(d1) / (S sigma sqrt(T))）。看涨与看跌期权相同。

    >>> round(float(gamma(100, 100, 0.05, 0.2, 1)), 4)
    0.0188
    """
    d1, _ = d1_d2(S, K, r, sigma, T)
    S, K, T, sigma = _check(S, K, T, sigma)
    out = norm.pdf(d1) / (S * sigma * np.sqrt(T))
    return float(out) if np.ndim(out) == 0 else out


def vega(S, K, r, sigma, T):
    """Vega（dV/dsigma = S pdf(d1) sqrt(T)），按波动率变动 1.00 计（除以 100 即每变动 1 个波动率点）。

    >>> round(float(vega(100, 100, 0.05, 0.2, 1)), 2)
    37.52
    """
    d1, _ = d1_d2(S, K, r, sigma, T)
    S, K, T, _ = _check(S, K, T, sigma)
    out = S * norm.pdf(d1) * np.sqrt(T)
    return float(out) if np.ndim(out) == 0 else out


def theta(S, K, r, sigma, T, kind: str = "call"):
    """Theta（按年计的 dV/dt；期权多头通常为负，除以 365 可得每日衰减）。

    >>> round(float(theta(100, 100, 0.05, 0.2, 1)), 2)
    -6.41
    """
    d1, d2 = d1_d2(S, K, r, sigma, T)
    S, K, T, sigma = _check(S, K, T, sigma)
    r = np.asarray(r, float)
    decay = -S * norm.pdf(d1) * sigma / (2 * np.sqrt(T))
    if kind == "call":
        out = decay - r * K * np.exp(-r * T) * norm.cdf(d2)
    elif kind == "put":
        out = decay + r * K * np.exp(-r * T) * norm.cdf(-d2)
    else:
        raise ValueError("kind 必须是 'call' 或 'put'")
    return float(out) if np.ndim(out) == 0 else out


def rho(S, K, r, sigma, T, kind: str = "call"):
    """Rho（dV/dr），按利率变动 1.00 计。

    >>> round(float(rho(100, 100, 0.05, 0.2, 1)), 2)
    53.23
    """
    _, d2 = d1_d2(S, K, r, sigma, T)
    S, K, T, _ = _check(S, K, T, sigma)
    disc = K * T * np.exp(-np.asarray(r, float) * T)
    if kind == "call":
        out = disc * norm.cdf(d2)
    elif kind == "put":
        out = -disc * norm.cdf(-d2)
    else:
        raise ValueError("kind 必须是 'call' 或 'put'")
    return float(out) if np.ndim(out) == 0 else out


def implied_vol(price, S, K, r, T, kind: str = "call", lo: float = 1e-6, hi: float = 5.0) -> float:
    """隐含波动率：满足 BS(sigma) = 市场价格 的 sigma（采用 Brent 求根法）。

    若期权价格超出无套利区间，则抛出 ValueError。

    >>> round(implied_vol(10.4506, 100, 100, 0.05, 1), 3)
    0.2
    """
    if kind not in ("call", "put"):
        raise ValueError("kind 必须是 'call' 或 'put'")
    if S <= 0 or K <= 0 or T <= 0:
        raise ValueError("S、K、T 必须为正数")
    f = black_scholes_call if kind == "call" else black_scholes_put
    disc = K * math.exp(-r * T)
    lower = max(S - disc, 0.0) if kind == "call" else max(disc - S, 0.0)
    upper = S if kind == "call" else disc
    if not (lower < price < upper):
        raise ValueError("期权价格超出无套利区间")
    g = lambda s: f(S, K, r, s, T) - price  # noqa: E731
    if g(lo) > 0 or g(hi) < 0:
        raise ValueError("在 [lo, hi] 区间内不存在隐含波动率解")
    return float(brentq(g, lo, hi, xtol=1e-12))


def gamma_pnl(gamma_, S, realized_vol, implied_vol_, dt):
    """Delta 对冲后的期权在 dt 年内的 Gamma 盈亏。

    P&L ~ 0.5 * Gamma * S^2 * (sigma_realized^2 - sigma_implied^2) * dt。

    >>> round(float(gamma_pnl(0.0188, 100, 0.30, 0.20, 1 / 252)), 4)
    0.0187
    """
    if np.any(np.asarray(realized_vol) < 0) or np.any(np.asarray(implied_vol_) < 0):
        raise ValueError("波动率不能为负")
    if np.any(np.asarray(dt) < 0):
        raise ValueError("dt 不能为负")
    out = 0.5 * np.asarray(gamma_) * np.asarray(S) ** 2 * (
        np.asarray(realized_vol) ** 2 - np.asarray(implied_vol_) ** 2
    ) * np.asarray(dt)
    return float(out) if np.ndim(out) == 0 else out


def breakeven_move(sigma_implied, S, dt):
    """Delta 对冲的做多 Gamma 头寸在单个时间步（dt）内的盈亏平衡波动幅度。

    当 |dS| = S * sigma_implied * sqrt(dt) 时对冲头寸达到盈亏平衡。

    >>> round(float(breakeven_move(0.20, 100, 1 / 252)), 3)
    1.26
    """
    if np.any(np.asarray(sigma_implied) < 0) or np.any(np.asarray(dt) < 0):
        raise ValueError("sigma_implied 和 dt 必须非负")
    out = np.asarray(S) * np.asarray(sigma_implied) * np.sqrt(np.asarray(dt))
    return float(out) if np.ndim(out) == 0 else out
