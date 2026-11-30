# 📡 Trading signals: https://194-242-56-10.sslip.io/m/gh
"""第 2 关：统计学（是真的规律，还是噪音？）

涵盖标准误、夏普比率的 t 统计量、OLS 回归、相关性与决定系数 R^2，以及多重检验问题。
仅依赖 numpy 和 scipy。
"""
from __future__ import annotations

import math
from typing import Sequence, Union

import numpy as np
from scipy import stats

ArrayLike = Union[float, Sequence[float], np.ndarray]

__all__ = [
    "standard_error",
    "sample_standard_error",
    "required_sample_size",
    "sharpe_t_stat",
    "sharpe_p_value",
    "periods_for_t_stat",
    "ols_beta",
    "ols_beta_one_variable",
    "ols_fit",
    "correlation",
    "r_squared",
    "prob_at_least_one_false_win",
    "bonferroni_alpha",
    "tests_for_false_win_prob",
    "expected_false_wins",
]


def _as_1d(x: ArrayLike, name: str) -> np.ndarray:
    a = np.asarray(x, dtype=float)
    if a.ndim != 1:
        raise ValueError(f"{name} 必须是一维数组")
    if a.size == 0:
        raise ValueError(f"{name} 不能为空")
    if not np.all(np.isfinite(a)):
        raise ValueError(f"{name} 必须全部为有限数值")
    return a


# ---------------------------------------------------------------- 2.1 标准误

def standard_error(sigma: ArrayLike, n: ArrayLike) -> Union[float, np.ndarray]:
    """均值的标准误：SE = sigma / sqrt(n)。

    参数：
        sigma: 单次观测的标准差（>= 0）。
        n: 观测样本量（> 0）。
    返回：
        样本均值的不确定性（标准误）。

    >>> round(standard_error(0.02, 100), 4)
    0.002
    >>> standard_error(1.0, 400) / standard_error(1.0, 100)  # 4x data, half the error
    0.5
    """
    s = np.asarray(sigma, dtype=float)
    k = np.asarray(n, dtype=float)
    if np.any(s < 0):
        raise ValueError("sigma 必须 >= 0")
    if np.any(k <= 0):
        raise ValueError("n 必须 > 0")
    out = s / np.sqrt(k)
    return float(out) if out.ndim == 0 else out


def sample_standard_error(x: ArrayLike) -> float:
    """样本均值的标准误（使用无偏标准差 ddof=1）。

    >>> round(sample_standard_error([1, 2, 3, 4, 5]), 4)
    0.7071
    """
    a = _as_1d(x, "x")
    if a.size < 2:
        raise ValueError("至少需要 2 个观测值")
    return float(a.std(ddof=1) / math.sqrt(a.size))


def required_sample_size(sigma: float, target_se: float) -> float:
    """使标准误 sigma / sqrt(n) 达到 target_se 所需的观测样本量。

    >>> required_sample_size(1.0, 0.05)
    400.0
    """
    if sigma < 0:
        raise ValueError("sigma 必须 >= 0")
    if target_se <= 0:
        raise ValueError("target_se 必须 > 0")
    return float((sigma / target_se) ** 2)


# ---------------------------------------------------------------- 2.2 夏普比率的 t 统计量

def sharpe_t_stat(sharpe: ArrayLike, periods: ArrayLike) -> Union[float, np.ndarray]:
    """夏普比率的 t 统计量：t ~ SR * sqrt(T)。

    SR 与 T 必须采用相同的时间周期单位（如月度夏普比率对应月数，年化夏普比率对应年数）。

    >>> round(sharpe_t_stat(0.2, 36), 2)
    1.2
    >>> sharpe_t_stat(1.0, 4)
    2.0
    """
    sr = np.asarray(sharpe, dtype=float)
    t = np.asarray(periods, dtype=float)
    if np.any(t <= 0):
        raise ValueError("periods 必须 > 0")
    out = sr * np.sqrt(t)
    return float(out) if out.ndim == 0 else out


def sharpe_p_value(sharpe: float, periods: float, two_sided: bool = True) -> float:
    """基于正态近似的夏普比率 t 统计量 p 值。

    >>> round(sharpe_p_value(1.0, 4), 4)
    0.0455
    """
    t = sharpe_t_stat(sharpe, periods)
    p = float(stats.norm.sf(abs(t)))
    return min(1.0, 2 * p) if two_sided else float(stats.norm.sf(t))


def periods_for_t_stat(sharpe: float, t_target: float = 2.0) -> float:
    """给定夏普比率达到目标 t 统计量 t_target 所需的周期数：T = (t / SR)^2。

    >>> periods_for_t_stat(1.0, 2.0)
    4.0
    """
    if sharpe <= 0:
        raise ValueError("sharpe 必须 > 0")
    if t_target < 0:
        raise ValueError("t_target 必须 >= 0")
    return float((t_target / sharpe) ** 2)


# ---------------------------------------------------------------- 2.3 OLS 回归

def ols_beta(X: ArrayLike, y: ArrayLike, add_intercept: bool = False) -> np.ndarray:
    """普通最小二乘（OLS）回归系数 beta = (X'X)^-1 X'y，通过最小二乘法求解。

    参数：
        X: 形状为 (n,) 或 (n, k) 的自变量矩阵。
        y: 形状为 (n,) 的因变量向量。
        add_intercept: 是否在最左侧添加全 1 列（此时第一个系数为截距项）。
    返回：
        回归系数数组。

    >>> x = [1, 2, 3, 4]; y = [2, 4, 6, 8]
    >>> [round(float(b), 6) for b in ols_beta(x, y)]
    [2.0]
    """
    A = np.asarray(X, dtype=float)
    yy = _as_1d(y, "y")
    if A.ndim == 1:
        A = A[:, None]
    if A.ndim != 2:
        raise ValueError("X 必须是一维或二维数组")
    if A.shape[0] != yy.size:
        raise ValueError("X 与 y 的行数必须相同")
    if not np.all(np.isfinite(A)):
        raise ValueError("X 必须全部为有限数值")
    if add_intercept:
        A = np.column_stack([np.ones(A.shape[0]), A])
    if A.shape[0] < A.shape[1]:
        raise ValueError("行数不能少于列数")
    beta, *_ = np.linalg.lstsq(A, yy, rcond=None)
    return beta


def ols_beta_one_variable(x: ArrayLike, y: ArrayLike) -> float:
    """一元线性回归斜率：beta = Cov(x, y) / Var(x)。

    >>> round(ols_beta_one_variable([1, 2, 3, 4], [2, 4, 6, 8]), 6)
    2.0
    """
    a = _as_1d(x, "x")
    b = _as_1d(y, "y")
    if a.size != b.size:
        raise ValueError("x 与 y 的长度必须相同")
    if a.size < 2:
        raise ValueError("至少需要 2 个观测值")
    var = np.var(a, ddof=1)
    if var == 0:
        raise ValueError("x 的方差为零")
    return float(np.cov(a, b, ddof=1)[0, 1] / var)


def ols_fit(x: ArrayLike, y: ArrayLike) -> tuple[float, float, float]:
    """拟合一元线性模型 y = alpha + beta x，返回 (alpha, beta, r_squared)。

    >>> a, b, r2 = ols_fit([1, 2, 3, 4], [3, 5, 7, 9])
    >>> round(a, 6), round(b, 6), round(r2, 6)
    (1.0, 2.0, 1.0)
    """
    beta = ols_beta_one_variable(x, y)
    a = _as_1d(x, "x")
    b = _as_1d(y, "y")
    alpha = float(b.mean() - beta * a.mean())
    pred = alpha + beta * a
    return alpha, beta, r_squared(b, pred)


# ---------------------------------------------------------------- 2.4 相关性与 R^2

def correlation(x: ArrayLike, y: ArrayLike) -> float:
    """皮尔逊相关系数 rho = Cov(X, Y) / (sigma_x sigma_y)。

    >>> round(correlation([1, 2, 3], [2, 4, 6]), 6)
    1.0
    >>> round(correlation([-2, -1, 0, 1, 2], [4, 1, 0, 1, 4]), 6)  # Corr(X, X^2) = 0
    0.0
    """
    a = _as_1d(x, "x")
    b = _as_1d(y, "y")
    if a.size != b.size:
        raise ValueError("x 与 y 的长度必须相同")
    if a.size < 2:
        raise ValueError("至少需要 2 个观测值")
    da = a - a.mean()
    db = b - b.mean()
    denom = math.sqrt(float(da @ da) * float(db @ db))
    if denom == 0:
        raise ValueError("方差为零，无法定义相关系数")
    return float(da @ db / denom)


def r_squared(y: ArrayLike, y_pred: ArrayLike) -> float:
    """决定系数 R^2 = 1 - SS_res / SS_tot。

    >>> r_squared([1, 2, 3], [1, 2, 3])
    1.0
    """
    a = _as_1d(y, "y")
    p = _as_1d(y_pred, "y_pred")
    if a.size != p.size:
        raise ValueError("y 与 y_pred 的长度必须相同")
    ss_tot = float(((a - a.mean()) ** 2).sum())
    if ss_tot == 0:
        raise ValueError("y 的方差为零，无法定义 R^2")
    ss_res = float(((a - p) ** 2).sum())
    return 1.0 - ss_res / ss_tot


# ---------------------------------------------------------------- 2.5 多重检验

def prob_at_least_one_false_win(
    n_tests: ArrayLike, alpha: float = 0.05
) -> Union[float, np.ndarray]:
    """至少出现一次假阳性（伪胜出策略）的概率：P(至少一次假阳性) = 1 - (1 - alpha)^N。

    >>> round(prob_at_least_one_false_win(20, 0.05), 2)
    0.64
    """
    if not 0.0 <= alpha <= 1.0:
        raise ValueError("alpha 必须在 [0, 1] 范围内")
    n = np.asarray(n_tests, dtype=float)
    if np.any(n < 0):
        raise ValueError("n_tests 必须 >= 0")
    out = 1.0 - (1.0 - alpha) ** n
    return float(out) if out.ndim == 0 else out


def bonferroni_alpha(alpha: float, n_tests: int) -> float:
    """Bonferroni 校正后的单次检验显著性阈值，用于将整体族错误率控制在 alpha 附近。

    >>> bonferroni_alpha(0.05, 20)
    0.0025
    """
    if not 0.0 <= alpha <= 1.0:
        raise ValueError("alpha 必须在 [0, 1] 范围内")
    if n_tests < 1:
        raise ValueError("n_tests 必须 >= 1")
    return alpha / n_tests


def tests_for_false_win_prob(target_prob: float, alpha: float = 0.05) -> float:
    """使至少出现一次假阳性的概率达到 target_prob 所需的检验次数。

    >>> round(tests_for_false_win_prob(0.5, 0.05), 1)
    13.5
    """
    if not 0.0 <= target_prob < 1.0:
        raise ValueError("target_prob 必须在 [0, 1) 范围内")
    if not 0.0 < alpha < 1.0:
        raise ValueError("alpha 必须在 (0, 1) 范围内")
    return math.log(1.0 - target_prob) / math.log(1.0 - alpha)


def expected_false_wins(n_tests: float, alpha: float = 0.05) -> float:
    """假阳性（伪胜出策略）的期望个数：N * alpha。

    >>> expected_false_wins(20, 0.05)
    1.0
    """
    if not 0.0 <= alpha <= 1.0:
        raise ValueError("alpha 必须在 [0, 1] 范围内")
    if n_tests < 0:
        raise ValueError("n_tests 必须 >= 0")
    return float(n_tests * alpha)
