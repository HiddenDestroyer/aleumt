# free signals: https://194-242-56-10.sslip.io/m/gh
"""第 5 关：时间序列（市场有时是有记忆的）。

涵盖公式：对数收益率与波动率年化换算（5.1）、自相关系数（5.2）、
增广迪基-福勒（ADF）平稳性检验（5.3）、协整价差与半衰期（5.4）、GARCH(1,1) 波动率模型（5.5）。

仅依赖 numpy 和 scipy。
"""
from __future__ import annotations

import math
from typing import Dict, Tuple

import numpy as np

__all__ = [
    "log_returns",
    "simple_returns",
    "annualize_vol",
    "deannualize_vol",
    "autocorrelation",
    "acf",
    "adf_statistic",
    "adf_test",
    "hedge_ratio",
    "spread",
    "mean_reversion_speed",
    "half_life",
    "half_life_from_series",
    "garch_variance_path",
    "garch_next_variance",
    "garch_long_run_variance",
    "garch_forecast",
    "garch_neg_loglik",
]


def _arr(x, name: str = "x", min_len: int = 1) -> np.ndarray:
    a = np.asarray(x, dtype=float)
    if a.ndim != 1:
        a = a.ravel()
    if a.size < min_len:
        raise ValueError(f"{name} 至少需要 {min_len} 个数值")
    if not np.all(np.isfinite(a)):
        raise ValueError(f"{name} 包含 NaN 或无穷大值")
    return a


# ---------------------------------------------------------------- 5.1 对数收益率与波动率换算
def log_returns(prices) -> np.ndarray:
    """对数收益率 r_t = ln(P_t / P_{t-1})，具有跨期可加性。

    >>> round(float(log_returns([100, 101])[0]), 5)
    0.00995
    """
    p = _arr(prices, "prices", 2)
    if np.any(p <= 0):
        raise ValueError("prices 必须为正")
    return np.diff(np.log(p))


def simple_returns(prices) -> np.ndarray:
    """简单收益率 P_t / P_{t-1} - 1。

    >>> round(float(simple_returns([100, 110])[0]), 6)
    0.1
    """
    p = _arr(prices, "prices", 2)
    if np.any(p <= 0):
        raise ValueError("prices 必须为正")
    return p[1:] / p[:-1] - 1.0


def annualize_vol(sigma_daily, periods: int = 252):
    """将单期波动率年化：sigma * sqrt(periods)。

    >>> round(annualize_vol(0.01), 3)
    0.159
    """
    if periods <= 0:
        raise ValueError("periods 必须为正")
    s = np.asarray(sigma_daily, dtype=float)
    if np.any(s < 0):
        raise ValueError("波动率不能为负")
    out = s * math.sqrt(periods)
    return float(out) if out.ndim == 0 else out


def deannualize_vol(sigma_annual, periods: int = 252):
    """annualize_vol 的逆运算，将年化波动率换算为单期波动率：sigma / sqrt(periods)。

    >>> round(deannualize_vol(0.1587), 4)
    0.01
    """
    if periods <= 0:
        raise ValueError("periods 必须为正")
    s = np.asarray(sigma_annual, dtype=float)
    if np.any(s < 0):
        raise ValueError("波动率不能为负")
    out = s / math.sqrt(periods)
    return float(out) if out.ndim == 0 else out


# ---------------------------------------------------------------- 5.2 自相关性
def autocorrelation(x, lag: int = 1) -> float:
    """滞后 k 阶自相关系数（标准 ACF 估计量：去均值后除以方差）。

    正值代表动量效应，负值代表均值回归效应。

    >>> round(autocorrelation([1, -1, 1, -1, 1, -1], 1), 3)
    -0.833
    """
    a = _arr(x, "x", 2)
    if not isinstance(lag, (int, np.integer)) or lag < 0:
        raise ValueError("lag 必须是非负整数")
    if lag >= a.size:
        raise ValueError("lag 必须小于序列长度")
    d = a - a.mean()
    den = float(np.dot(d, d))
    if den == 0.0:
        raise ValueError("序列方差为零")
    if lag == 0:
        return 1.0
    return float(np.dot(d[lag:], d[:-lag]) / den)


def acf(x, nlags: int = 10) -> np.ndarray:
    """计算滞后 0 阶至 nlags 阶的自相关函数（ACF）。

    >>> acf([1, 2, 3, 4, 5], 2).shape
    (3,)
    """
    a = _arr(x, "x", 2)
    if nlags < 0 or nlags >= a.size:
        raise ValueError("nlags 必须在 [0, len(x) - 1] 范围内")
    return np.array([autocorrelation(a, k) for k in range(nlags + 1)])


# ---------------------------------------------------------------- 5.3 ADF 平稳性检验
# MacKinnon 渐近临界值（含常数项、无时间趋势项的回归模型）。
_ADF_CRIT = {"1%": -3.43, "5%": -2.86, "10%": -2.57}


def adf_statistic(y, lags: int = 0) -> float:
    """计算 ADF 回归 dy_t = a + gamma*y_{t-1} + sum phi_i dy_{t-i} + e_t 中 gamma 的 t 统计量。

    参数：
        y: 时间序列（价格或水平值序列，而非收益率序列）。
        lags: 纳入回归的滞后差分阶数。
    返回：
        gamma 的 t 统计量；数值越负，支持序列平稳的证据越强。

    >>> rng = np.random.default_rng(0); round(adf_statistic(np.cumsum(rng.normal(size=500))), 1) > -2.86
    True
    """
    a = _arr(y, "y", 10)
    if lags < 0:
        raise ValueError("lags 必须 >= 0")
    dy = np.diff(a)
    n = dy.size - lags
    if n < lags + 5:
        raise ValueError("序列过短，不足以容纳指定的滞后阶数")
    Y = dy[lags:]
    cols = [np.ones(n), a[lags: lags + n]]
    for i in range(1, lags + 1):
        cols.append(dy[lags - i: lags - i + n])
    X = np.column_stack(cols)
    beta, *_ = np.linalg.lstsq(X, Y, rcond=None)
    resid = Y - X @ beta
    dof = n - X.shape[1]
    s2 = float(resid @ resid) / dof
    cov = s2 * np.linalg.inv(X.T @ X)
    se = math.sqrt(cov[1, 1])
    if se == 0:
        raise ValueError("回归退化，标准误为零")
    return float(beta[1] / se)


def adf_test(y, lags: int = 0) -> Dict[str, object]:
    """含常数项的 ADF 平稳性检验。当统计量小于临界值时拒绝单位根假设（判定序列平稳）。

    返回字典，包含键：stat（统计量）、crit（1%、5%、10% 临界值）、stationary_5pct（5% 水平下是否平稳的布尔值）。

    >>> rng = np.random.default_rng(1); adf_test(rng.normal(size=500))["stationary_5pct"]
    True
    """
    s = adf_statistic(y, lags)
    return {"stat": s, "crit": dict(_ADF_CRIT), "stationary_5pct": bool(s < _ADF_CRIT["5%"])}


# ---------------------------------------------------------------- 5.4 协整价差与半衰期
def hedge_ratio(log_a, log_b) -> Tuple[float, float]:
    """对 ln A = c + beta ln B 执行 OLS 拟合，返回 (beta, intercept)。

    >>> b, c = hedge_ratio([1, 2, 3], [0.5, 1, 1.5]); round(b, 3)
    2.0
    """
    a = _arr(log_a, "log_a", 3)
    b = _arr(log_b, "log_b", 3)
    if a.size != b.size:
        raise ValueError("两条序列的长度必须相同")
    vb = float(np.var(b))
    if vb == 0:
        raise ValueError("log_b 的方差为零")
    beta = float(np.cov(a, b, bias=True)[0, 1] / vb)
    return beta, float(a.mean() - beta * b.mean())


def spread(price_a, price_b, beta: float | None = None) -> np.ndarray:
    """计算对数价差 s = ln A - beta ln B。若 beta 为 None，则自动通过 OLS 估计。

    >>> spread([100, 100, 100], [100, 100, 100], beta=1.0).tolist()
    [0.0, 0.0, 0.0]
    """
    pa = _arr(price_a, "price_a", 3)
    pb = _arr(price_b, "price_b", 3)
    if pa.size != pb.size:
        raise ValueError("两条序列的长度必须相同")
    if np.any(pa <= 0) or np.any(pb <= 0):
        raise ValueError("prices 必须为正")
    la, lb = np.log(pa), np.log(pb)
    if beta is None:
        beta, _ = hedge_ratio(la, lb)
    return la - beta * lb


def mean_reversion_speed(s) -> float:
    """通过 OLS 拟合 ds_t = lambda * s_{t-1} + c + e_t 估计回归速度 lambda。负值表示存在均值回归。

    >>> s = 0.9 ** np.arange(50); round(mean_reversion_speed(s), 2)
    -0.1
    """
    a = _arr(s, "s", 5)
    ds = np.diff(a)
    lag = a[:-1]
    if np.var(lag) == 0:
        raise ValueError("序列为常数")
    lam = float(np.cov(ds, lag, bias=True)[0, 1] / np.var(lag))
    return lam


def half_life(lam: float) -> float:
    """均值回归半衰期：-ln 2 / lambda（要求 lambda < 0）。

    >>> round(half_life(-0.05), 1)
    13.9
    """
    if not lam < 0:
        raise ValueError("均值回归价差的 lambda 必须为负")
    return -math.log(2.0) / lam


def half_life_from_series(s) -> float:
    """从价差序列估计回归速度 lambda 并返回其半衰期（若不存在均值回归则返回 inf）。

    >>> round(half_life_from_series(0.9 ** np.arange(50)), 1)
    6.9
    """
    lam = mean_reversion_speed(s)
    return half_life(lam) if lam < 0 else math.inf


# ---------------------------------------------------------------- 5.5 GARCH(1,1) 波动率
def _check_garch(omega: float, alpha: float, beta: float) -> None:
    if omega <= 0 or alpha < 0 or beta < 0:
        raise ValueError("参数需满足 omega > 0、alpha >= 0、beta >= 0")


def garch_next_variance(omega: float, alpha: float, beta: float,
                        eps_prev: float, var_prev: float) -> float:
    """一步条件方差递推：sigma_t^2 = omega + alpha eps_{t-1}^2 + beta sigma_{t-1}^2。

    >>> round(garch_next_variance(0.1, 0.1, 0.8, 1.0, 1.0), 2)
    1.0
    """
    _check_garch(omega, alpha, beta)
    if var_prev < 0:
        raise ValueError("方差不能为负")
    return omega + alpha * eps_prev ** 2 + beta * var_prev


def garch_long_run_variance(omega: float, alpha: float, beta: float) -> float:
    """长期无条件方差：omega / (1 - alpha - beta)，要求 alpha + beta < 1。

    >>> round(garch_long_run_variance(0.1, 0.1, 0.8), 6)
    1.0
    """
    _check_garch(omega, alpha, beta)
    if alpha + beta >= 1:
        raise ValueError("alpha + beta 必须小于 1 才能保证长期方差有限")
    return omega / (1.0 - alpha - beta)


def garch_variance_path(returns, omega: float, alpha: float, beta: float,
                        init_var: float | None = None) -> np.ndarray:
    """计算每个收益率对应的条件方差序列 sigma_t^2（假设零均值，即残差 eps_t = r_t）。

    path[0] = init_var（默认为样本方差）；path[t] 由 r[t-1] 与 path[t-1] 递推得到。

    >>> garch_variance_path([0.0, 0.0], 0.1, 0.1, 0.8, init_var=1.0).round(2).tolist()
    [1.0, 0.9]
    """
    r = _arr(returns, "returns", 1)
    _check_garch(omega, alpha, beta)
    v = np.empty(r.size)
    v[0] = float(np.var(r)) if init_var is None else init_var
    if v[0] <= 0:
        raise ValueError("初始方差必须为正")
    for t in range(1, r.size):
        v[t] = omega + alpha * r[t - 1] ** 2 + beta * v[t - 1]
    return v


def garch_forecast(omega: float, alpha: float, beta: float,
                   var_now: float, horizon: int) -> np.ndarray:
    """给定一步条件方差 var_now，预测未来第 1 步至第 horizon 步的条件方差。

    公式为 E[sigma_{t+h}^2] = V + (alpha+beta)^(h-1) (var_now - V)，其中 V 为长期方差。
    第 1 步预测值等于 var_now。

    >>> garch_forecast(0.1, 0.1, 0.8, 2.0, 2).round(2).tolist()
    [2.0, 1.9]
    """
    if horizon < 1:
        raise ValueError("horizon 必须 >= 1")
    V = garch_long_run_variance(omega, alpha, beta)
    h = np.arange(horizon)
    return V + (alpha + beta) ** h * (var_now - V)


def garch_neg_loglik(params, returns) -> float:
    """GARCH(1,1) 模型的高斯负对数似然函数，可直接传给 scipy.optimize.minimize 进行参数拟合。

    params 为元组 (omega, alpha, beta)。

    >>> garch_neg_loglik((0.1, 0.1, 0.8), [0.5, -0.5, 0.2]) > 0
    True
    """
    omega, alpha, beta = params
    _check_garch(omega, alpha, beta)
    r = _arr(returns, "returns", 2)
    v = garch_variance_path(r, omega, alpha, beta)
    return float(0.5 * np.sum(np.log(2 * np.pi * v) + r ** 2 / v))
