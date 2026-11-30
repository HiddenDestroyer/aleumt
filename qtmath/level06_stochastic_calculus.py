"""第 6 关：随机微积分（随机路径的数学）。

业界常用工具：numpy（蒙特卡洛模拟）。

公式清单：
    6.1 随机游走
    6.2 布朗运动
    6.3 几何布朗运动
    6.4 伊藤引理
    6.5 鞅与赌徒破产问题
"""
from __future__ import annotations

import math
from typing import Optional, Union

import numpy as np

__all__ = [
    "random_walk_variance",
    "random_walk_typical_distance",
    "simulate_random_walk",
    "brownian_increments",
    "simulate_brownian_motion",
    "quadratic_variation",
    "gbm_terminal_price",
    "gbm_expected_price",
    "simulate_gbm",
    "gbm_log_drift",
    "volatility_drag",
    "ito_drift",
    "ito_diffusion",
    "ito_log_drift",
    "gamblers_ruin_win_probability",
    "gamblers_ruin_unfair",
    "simulate_gamblers_ruin",
    "doubling_strategy_ruin_probability",
]

ArrayLike = Union[float, int, np.ndarray, list, tuple]


def _check_nonneg(name: str, value: float) -> None:
    if not np.isfinite(value) or value < 0:
        raise ValueError(f"{name} 必须是 >= 0 的有限数值，实际得到 {value!r}")


def _rng(seed: Optional[int]) -> np.random.Generator:
    return np.random.default_rng(seed)


# ---------------------------------------------------------------- 6.1 随机游走

def random_walk_variance(t: ArrayLike, sigma: float = 1.0) -> np.ndarray:
    """随机游走经过 t 步后的方差：Var = t * sigma^2。

    参数：
        t: 步数（或时间），>= 0。
        sigma: 单步标准差，>= 0。
    返回：
        S_t - S_0 的方差。

    >>> float(random_walk_variance(100))
    100.0
    """
    _check_nonneg("sigma", sigma)
    t_arr = np.asarray(t, dtype=float)
    if np.any(t_arr < 0):
        raise ValueError("t 必须 >= 0")
    return t_arr * sigma**2


def random_walk_typical_distance(t: ArrayLike, sigma: float = 1.0) -> np.ndarray:
    """偏离起点的典型距离（一个标准差）：sigma * sqrt(t)。

    >>> float(random_walk_typical_distance(100))
    10.0
    """
    return np.sqrt(random_walk_variance(t, sigma))


def simulate_random_walk(
    n_steps: int, n_paths: int = 1, s0: float = 0.0, seed: Optional[int] = None
) -> np.ndarray:
    """模拟公平的 +1/-1 随机游走。

    返回：
        形状为 (n_paths, n_steps + 1) 的数组；第 0 列为 s0。

    >>> simulate_random_walk(100, 5, seed=1).shape
    (5, 101)
    """
    if n_steps < 0 or n_paths < 1:
        raise ValueError("必须满足 n_steps >= 0 且 n_paths >= 1")
    steps = _rng(seed).choice([-1.0, 1.0], size=(n_paths, n_steps))
    out = np.empty((n_paths, n_steps + 1))
    out[:, 0] = s0
    out[:, 1:] = s0 + np.cumsum(steps, axis=1)
    return out


# ---------------------------------------------------------------- 6.2 布朗运动

def brownian_increments(
    n_steps: int, t: float = 1.0, n_paths: int = 1, seed: Optional[int] = None
) -> np.ndarray:
    """独立布朗增量 dW ~ N(0, dt)，其中 dt = t / n_steps。

    返回：
        形状为 (n_paths, n_steps) 的数组。

    >>> brownian_increments(250, 1.0, 3, seed=0).shape
    (3, 250)
    """
    if n_steps < 1 or n_paths < 1:
        raise ValueError("n_steps 和 n_paths 必须 >= 1")
    if not np.isfinite(t) or t <= 0:
        raise ValueError("t 必须 > 0")
    dt = t / n_steps
    return _rng(seed).normal(0.0, math.sqrt(dt), size=(n_paths, n_steps))


def simulate_brownian_motion(
    n_steps: int, t: float = 1.0, n_paths: int = 1, seed: Optional[int] = None
) -> np.ndarray:
    """模拟布朗运动路径 W，满足 W_0 = 0，W_t ~ N(0, t)。

    返回：
        形状为 (n_paths, n_steps + 1) 的数组。

    >>> simulate_brownian_motion(10, 1.0, 2, seed=0)[:, 0].tolist()
    [0.0, 0.0]
    """
    dw = brownian_increments(n_steps, t, n_paths, seed)
    out = np.zeros((n_paths, n_steps + 1))
    out[:, 1:] = np.cumsum(dw, axis=1)
    return out


def quadratic_variation(path: ArrayLike) -> float:
    """路径增量的平方和。对于布朗运动，该值趋近于 t，
    这正是 (dW)^2 = dt 的含义。

    >>> round(quadratic_variation([0.0, 1.0, 0.0]), 6)
    2.0
    """
    p = np.asarray(path, dtype=float)
    if p.ndim != 1 or p.size < 2:
        raise ValueError("path 必须是至少包含 2 个点的一维数组")
    return float(np.sum(np.diff(p) ** 2))


# ---------------------------------------------------------------- 6.3 几何布朗运动

def gbm_terminal_price(
    s0: ArrayLike, mu: float, sigma: float, t: float, w_t: ArrayLike
) -> np.ndarray:
    """几何布朗运动（GBM）的精确解：S_t = S0 * exp((mu - sigma^2/2) t + sigma W_t)。

    当 s0 > 0 时结果恒为正。

    >>> round(float(gbm_terminal_price(100, 0.1, 0.2, 1.0, 0.0)), 4)
    108.3287
    """
    _check_nonneg("sigma", sigma)
    _check_nonneg("t", t)
    s0_arr = np.asarray(s0, dtype=float)
    if np.any(s0_arr <= 0):
        raise ValueError("s0 必须 > 0")
    return s0_arr * np.exp((mu - 0.5 * sigma**2) * t + sigma * np.asarray(w_t, dtype=float))


def gbm_expected_price(s0: float, mu: float, t: float) -> float:
    """期望价格 E[S_t] = S0 * exp(mu t)。

    >>> round(gbm_expected_price(100, 0.1, 1.0), 4)
    110.5171
    """
    if s0 <= 0:
        raise ValueError("s0 必须 > 0")
    _check_nonneg("t", t)
    return float(s0 * math.exp(mu * t))


def simulate_gbm(
    s0: float, mu: float, sigma: float, t: float, n_steps: int,
    n_paths: int = 1, seed: Optional[int] = None,
) -> np.ndarray:
    """使用精确离散化方法模拟几何布朗运动（GBM）路径，形状为 (n_paths, n_steps + 1)。

    >>> bool((simulate_gbm(100, 0.05, 0.2, 1.0, 50, 4, seed=0) > 0).all())
    True
    """
    if s0 <= 0:
        raise ValueError("s0 必须 > 0")
    _check_nonneg("sigma", sigma)
    dw = brownian_increments(n_steps, t, n_paths, seed)
    dt = t / n_steps
    log_inc = (mu - 0.5 * sigma**2) * dt + sigma * dw
    out = np.empty((n_paths, n_steps + 1))
    out[:, 0] = s0
    out[:, 1:] = s0 * np.exp(np.cumsum(log_inc, axis=1))
    return out


def gbm_log_drift(mu: float, sigma: float) -> float:
    """ln S 的漂移率：mu - sigma^2 / 2（典型复利增长率）。

    >>> round(gbm_log_drift(0.10, 0.20), 4)
    0.08
    """
    _check_nonneg("sigma", sigma)
    return float(mu - 0.5 * sigma**2)


def volatility_drag(sigma: float) -> float:
    """波动率拖累：每年 sigma^2 / 2，即算术平均收益率 mu
    与复利（对数）增长率之间的差距。

    >>> round(volatility_drag(0.20), 4)
    0.02
    """
    _check_nonneg("sigma", sigma)
    return float(0.5 * sigma**2)


# ---------------------------------------------------------------- 6.4 伊藤引理

def ito_drift(
    f_t: ArrayLike, f_x: ArrayLike, f_xx: ArrayLike, mu: ArrayLike, sigma: ArrayLike
) -> np.ndarray:
    """在 dX = mu dt + sigma dW 下 df 的漂移项：f_t + mu f_x + 1/2 sigma^2 f_xx。

    其中 mu 和 sigma 为 X 的绝对漂移率与绝对扩散率。

    >>> float(ito_drift(0.0, 1.0, 0.0, 0.1, 0.2))
    0.1
    """
    sig = np.asarray(sigma, dtype=float)
    if np.any(sig < 0):
        raise ValueError("sigma 必须 >= 0")
    return (np.asarray(f_t, dtype=float) + np.asarray(mu, dtype=float) * np.asarray(f_x, dtype=float)
            + 0.5 * sig**2 * np.asarray(f_xx, dtype=float))


def ito_diffusion(f_x: ArrayLike, sigma: ArrayLike) -> np.ndarray:
    """df 中 dW 的系数：sigma * f_x。

    >>> float(ito_diffusion(2.0, 0.5))
    1.0
    """
    sig = np.asarray(sigma, dtype=float)
    if np.any(sig < 0):
        raise ValueError("sigma 必须 >= 0")
    return sig * np.asarray(f_x, dtype=float)


def ito_log_drift(mu: float, sigma: float) -> float:
    """对 dS = mu S dt + sigma S dW 中的 f = ln S 应用伊藤引理。
    由于 f_x = 1/S，f_xx = -1/S^2，d(ln S) 的漂移率为 mu - sigma^2/2。

    >>> round(ito_log_drift(0.10, 0.20), 4)
    0.08
    """
    _check_nonneg("sigma", sigma)
    # 绝对漂移率 mu*S，绝对扩散率 sigma*S，在 S = 1 处取值（与尺度无关）
    return float(ito_drift(0.0, 1.0, -1.0, mu, sigma))


# ---------------------------------------------------------------- 6.5 鞅与赌徒破产问题

def gamblers_ruin_win_probability(start: float, target: float) -> float:
    """公平博弈，在 0 或 target 处停止：P(达到 target) = start / target。

    >>> gamblers_ruin_win_probability(30, 100)
    0.3
    """
    if target <= 0:
        raise ValueError("target 必须 > 0")
    if start < 0 or start > target:
        raise ValueError("start 必须在 [0, target] 范围内")
    return float(start / target)


def gamblers_ruin_unfair(start: int, target: int, p: float) -> float:
    """单次胜率为 p 的 +1/-1 博弈中，在归零前达到 target 的概率 P(先达 target)。
    当 p = 0.5 时等于 start / target。

    >>> round(gamblers_ruin_unfair(30, 100, 0.5), 4)
    0.3
    """
    if not 0.0 <= p <= 1.0:
        raise ValueError("p 必须在 [0, 1] 范围内")
    if target <= 0 or start < 0 or start > target:
        raise ValueError("必须满足 0 <= start <= target 且 target > 0")
    if start == 0:
        return 0.0
    if start == target:
        return 1.0
    if p == 0.5:
        return start / target
    if p == 0.0:
        return 0.0
    if p == 1.0:
        return 1.0
    r = (1 - p) / p
    return float((1 - r**start) / (1 - r**target))


def simulate_gamblers_ruin(
    start: int, target: int, p: float = 0.5, n_paths: int = 10000,
    seed: Optional[int] = None,
) -> float:
    """通过蒙特卡洛模拟估计 +1/-1 博弈中在归零前达到 target 的概率。

    >>> 0.2 < simulate_gamblers_ruin(30, 100, 0.5, 2000, seed=0) < 0.4
    True
    """
    if not 0.0 <= p <= 1.0:
        raise ValueError("p 必须在 [0, 1] 范围内")
    if target <= 0 or start < 0 or start > target or n_paths < 1:
        raise ValueError("必须满足 0 <= start <= target、target > 0 且 n_paths >= 1")
    rng = _rng(seed)
    pos = np.full(n_paths, float(start))
    active = (pos > 0) & (pos < target)
    while active.any():
        step = np.where(rng.random(n_paths) < p, 1.0, -1.0)
        pos = np.where(active, pos + step, pos)
        active = (pos > 0) & (pos < target)
    return float(np.mean(pos >= target))


def doubling_strategy_ruin_probability(
    bankroll: float, first_bet: float = 1.0, p: float = 0.5
) -> float:
    """加倍下注（马丁格尔）策略遭遇本金无法覆盖的连败的概率：
    即连续亏损 k 次使得 first_bet * (2^k - 1) > bankroll。
    每一轮要么小赚（+first_bet），要么彻底爆仓；在公平博弈中，
    期望收益仍为 0（鞅性质），极小概率的爆仓恰好抵消频繁的小额盈利。

    返回单轮以爆仓告终的概率。

    >>> round(doubling_strategy_ruin_probability(1023, 1.0, 0.5), 6)
    0.000977
    """
    if bankroll <= 0 or first_bet <= 0:
        raise ValueError("bankroll 和 first_bet 必须 > 0")
    if not 0.0 <= p <= 1.0:
        raise ValueError("p 必须在 [0, 1] 范围内")
    # k = 本金能承受的最大连败次数：
    # first_bet * (2^k - 1) <= bankroll。破产即连续亏损 k 次，概率为 (1-p)^k。
    k = int(math.floor(math.log2(bankroll / first_bet + 1.0) + 1e-12))
    return float((1.0 - p) ** k)
