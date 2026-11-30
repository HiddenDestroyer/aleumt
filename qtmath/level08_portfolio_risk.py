# 📡 Trading signals: https://194-242-56-10.sslip.io/m/gh
"""第 8 关：投资组合与风险管理（下注多少，最多会亏多少）。

公式涵盖：CAPM（8.1）、Fama-French 三因子模型（8.2）、夏普比率（8.3）、
凯利公式（8.4）、在险价值 VaR、预期亏损 ES 与最大回撤（8.5）。
"""
from __future__ import annotations

import math
from typing import Sequence, Union

import numpy as np
from scipy.stats import norm

ArrayLike = Union[float, Sequence[float], np.ndarray]

__all__ = [
    "beta",
    "capm_expected_return",
    "alpha",
    "ols_factor_loadings",
    "fama_french_expected_excess",
    "sharpe_ratio",
    "annualize_sharpe",
    "kelly_bet_fraction",
    "kelly_continuous",
    "parametric_var",
    "parametric_es",
    "max_drawdown",
]


def _arr(x: ArrayLike, name: str) -> np.ndarray:
    a = np.asarray(x, dtype=float)
    if not np.all(np.isfinite(a)):
        raise ValueError(f"{name} 必须全部为有限数值")
    return a


def beta(asset_returns: ArrayLike, market_returns: ArrayLike) -> float:
    """贝塔系数 Beta = Cov(R_i, R_m) / Var(R_m)。

    >>> round(beta([0.02, 0.04, 0.06], [0.01, 0.02, 0.03]), 6)
    2.0
    """
    a = _arr(asset_returns, "asset_returns")
    m = _arr(market_returns, "market_returns")
    if a.ndim != 1 or a.shape != m.shape or a.size < 2:
        raise ValueError("需要两个等长且长度 >= 2 的一维序列")
    var_m = np.var(m, ddof=1)
    if var_m == 0:
        raise ValueError("市场收益率方差为零")
    return float(np.cov(a, m, ddof=1)[0, 1] / var_m)


def capm_expected_return(beta_i: float, rf: float, market_return: float) -> float:
    """CAPM 模型：E[R_i] = rf + beta * (E[R_m] - rf)。

    >>> round(capm_expected_return(1.5, 0.03, 0.08), 4)
    0.105
    """
    return float(rf + beta_i * (market_return - rf))


def alpha(realized_return: float, beta_i: float, rf: float, market_return: float) -> float:
    """阿尔法 Alpha = 实际收益率减去 CAPM 预期收益率。

    >>> round(alpha(0.12, 1.5, 0.03, 0.08), 4)
    0.015
    """
    return float(realized_return - capm_expected_return(beta_i, rf, market_return))


def ols_factor_loadings(excess_returns: ArrayLike, factors: ArrayLike) -> np.ndarray:
    """对 R_i - rf = alpha + b*MKT + s*SMB + h*HML + eps 进行普通最小二乘（OLS）拟合。

    参数：
        excess_returns: 形状为 (T,)，资产收益减去无风险利率。
        factors: 形状为 (T, k)（单因子时可为 (T,)），例如列为 MKT、SMB、HML。
    返回：
        系数数组 [alpha, b_1, ..., b_k]。

    >>> f = [[1, 0, 0], [0, 1, 0], [0, 0, 1], [1, 1, 1], [2, 1, 0]]
    >>> y = [0.01 + 1.0*a + 0.5*b + 0.2*c for a, b, c in f]
    >>> [round(float(v), 6) for v in ols_factor_loadings(y, f)]
    [0.01, 1.0, 0.5, 0.2]
    """
    y = _arr(excess_returns, "excess_returns")
    x = _arr(factors, "factors")
    if x.ndim == 1:
        x = x[:, None]
    if y.ndim != 1 or x.ndim != 2 or x.shape[0] != y.shape[0]:
        raise ValueError("输入形状必须为 (T,) 和 (T, k)")
    if y.shape[0] <= x.shape[1] + 1:
        raise ValueError("样本观测数必须多于待估参数个数")
    design = np.column_stack([np.ones(y.shape[0]), x])
    coef, *_ = np.linalg.lstsq(design, y, rcond=None)
    return coef


def fama_french_expected_excess(
    alpha_i: float, b: float, s: float, h: float, mkt: float, smb: float, hml: float
) -> float:
    """模型预期超额收益：alpha + b*MKT + s*SMB + h*HML（误差项均值为 0）。

    >>> round(fama_french_expected_excess(0.0, 1.0, 0.5, 0.3, 0.06, 0.02, 0.03), 4)
    0.079
    """
    return float(alpha_i + b * mkt + s * smb + h * hml)


def sharpe_ratio(returns: ArrayLike, rf: float = 0.0) -> float:
    """夏普比率 = mean(R - rf) / std(R)（样本标准差，单期口径）。

    >>> round(sharpe_ratio([0.02, 0.0, 0.01, 0.03]), 4)
    1.1619
    """
    r = _arr(returns, "returns")
    if r.ndim != 1 or r.size < 2:
        raise ValueError("需要长度 >= 2 的一维序列")
    sd = np.std(r, ddof=1)
    if sd == 0:
        raise ValueError("波动率为零：夏普比率无定义")
    return float((np.mean(r) - rf) / sd)


def annualize_sharpe(sr_period: float, periods_per_year: float = 252) -> float:
    """年化夏普比率：SR_year = SR_period * sqrt(periods_per_year)。

    >>> round(annualize_sharpe(0.1), 2)
    1.59
    """
    if periods_per_year <= 0:
        raise ValueError("periods_per_year 必须为正数")
    return float(sr_period * math.sqrt(periods_per_year))


def kelly_bet_fraction(p: float, b: float = 1.0) -> float:
    """离散下注的凯利公式：f* = (b*p - q) / b，其中 q = 1 - p，b 为净赔率。

    结果为负表示没有优势（不应下注）。

    >>> round(kelly_bet_fraction(0.55, 1.0), 4)
    0.1
    """
    if not 0.0 <= p <= 1.0:
        raise ValueError("p 必须在 [0, 1] 范围内")
    if b <= 0:
        raise ValueError("b 必须为正数")
    return float((b * p - (1.0 - p)) / b)


def kelly_continuous(mu: float, rf: float, sigma: float) -> float:
    """连续资产的凯利最优杠杆：f* = (mu - rf) / sigma^2。

    >>> round(kelly_continuous(0.10, 0.02, 0.20), 4)
    2.0
    """
    if sigma <= 0:
        raise ValueError("sigma 必须为正数")
    return float((mu - rf) / sigma**2)


def parametric_var(sigma: float, value: float, confidence: float = 0.95) -> float:
    """正态分布参数法在险价值 VaR = z * sigma * V（95% 置信水平下 z ≈ 1.645；此处使用精确分位数）。

    >>> round(parametric_var(0.02, 1_000_000, 0.95), -2)
    32900.0
    """
    if sigma < 0:
        raise ValueError("sigma 必须非负")
    if value < 0:
        raise ValueError("value 必须非负")
    if not 0.0 < confidence < 1.0:
        raise ValueError("confidence 必须在 (0, 1) 开区间内")
    return float(norm.ppf(confidence) * sigma * value)


def parametric_es(sigma: float, value: float, confidence: float = 0.95) -> float:
    """正态分布预期亏损（Expected Shortfall）= sigma * phi(z) / (1 - c) * V。

    >>> round(parametric_es(0.02, 1_000_000, 0.95), -2)
    41300.0
    """
    if sigma < 0:
        raise ValueError("sigma 必须非负")
    if value < 0:
        raise ValueError("value 必须非负")
    if not 0.0 < confidence < 1.0:
        raise ValueError("confidence 必须在 (0, 1) 开区间内")
    z = norm.ppf(confidence)
    return float(sigma * norm.pdf(z) / (1.0 - confidence) * value)


def max_drawdown(equity: ArrayLike) -> float:
    """净值曲线从阶段高点到后续低点的最大跌幅，返回正的小数比例。

    >>> round(max_drawdown([100, 120, 90, 110, 80, 130]), 4)
    0.3333
    """
    e = _arr(equity, "equity")
    if e.ndim != 1 or e.size < 1:
        raise ValueError("需要非空的一维净值曲线")
    if np.any(e <= 0):
        raise ValueError("净值必须全部为正数")
    peaks = np.maximum.accumulate(e)
    return float(np.max((peaks - e) / peaks))
