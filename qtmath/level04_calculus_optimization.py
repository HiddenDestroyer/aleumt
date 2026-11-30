# free signals: https://194-242-56-10.sslip.io/m/gh
"""第 4 关：微积分与最优化（寻找最优决策）。

五个核心工具：泰勒展开、梯度下降、拉格朗日乘数法、均值-方差组合权重以及琴生不等式（波动率拖累）。
仅依赖 numpy 和 scipy。
"""
from __future__ import annotations

from typing import Callable, Sequence

import numpy as np

__all__ = [
    "taylor_approx",
    "sqrt_taylor",
    "option_pnl_taylor",
    "gradient_descent",
    "gd_converges",
    "max_stable_learning_rate",
    "lagrange_max_product",
    "equality_constrained_quadratic",
    "mean_variance_weights",
    "mean_variance_weights_budget",
    "volatility_drag_growth",
    "jensen_gap",
    "round_trip_return",
]


# ---------------------------------------------------------------- 4.1 泰勒展开
def taylor_approx(f0, f1, f2, h):
    """二阶泰勒近似：f(x+h) ~ f(x) + f'(x) h + 0.5 f''(x) h^2。

    参数：
        f0: f(x) 的值。
        f1: 一阶导数 f'(x)。
        f2: 二阶导数 f''(x)。
        h: 步长（浮点数或数组）。
    返回：
        f(x+h) 的二阶近似值。

    >>> round(taylor_approx(10.0, 0.05, -0.0025, 1.0), 4)
    10.0488
    """
    h = np.asarray(h, dtype=float)
    out = f0 + f1 * h + 0.5 * f2 * h**2
    return float(out) if np.ndim(out) == 0 else out


def sqrt_taylor(n: float, base: float) -> float:
    """在邻近点 base**2 处通过二阶泰勒展开近似计算 sqrt(n)。

    参数：
        n: 被开方数（>= 0）。
        base: 基准值（> 0，其平方接近 n）。
    返回：
        sqrt(n) 的二阶泰勒估计值。

    >>> round(sqrt_taylor(101, 10), 4)
    10.0499
    """
    if n < 0 or base <= 0:
        raise ValueError("n 必须 >= 0 且 base 必须 > 0")
    x = base**2
    f0 = base
    f1 = 0.5 / base
    f2 = -0.25 / base**3
    return float(taylor_approx(f0, f1, f2, n - x))


def option_pnl_taylor(delta: float, gamma: float, theta: float, d_s, dt: float = 0.0):
    """期权盈亏的泰勒近似：delta*dS + 0.5*gamma*dS^2 + theta*dt。

    参数：
        delta: 期权 Delta。
        gamma: 期权 Gamma。
        theta: 期权 Theta（每单位 dt 的时间衰减）。
        d_s: 标的价格变动（浮点数或数组）。
        dt: 时间步长。
    返回：
        期权的近似盈亏。

    >>> option_pnl_taylor(0.5, 0.1, -0.02, 2.0, 1.0)
    1.18
    """
    d_s = np.asarray(d_s, dtype=float)
    out = delta * d_s + 0.5 * gamma * d_s**2 + theta * dt
    return round(float(out), 12) if np.ndim(out) == 0 else out


# ------------------------------------------------------- 4.2 梯度下降
def gradient_descent(
    grad: Callable[[np.ndarray], np.ndarray],
    theta0,
    lr: float,
    n_steps: int = 100,
    tol: float = 0.0,
) -> np.ndarray:
    """基础梯度下降法：theta <- theta - lr * grad(theta)。

    参数：
        grad: 梯度函数。
        theta0: 初始参数值。
        lr: 学习率（> 0）。
        n_steps: 最大迭代步数。
        tol: 步长收敛容忍阈值（> 0 时启用提前停止）。
    返回：
        最终参数数组（0 维输入将返回单元素数组）。

    >>> float(gradient_descent(lambda t: 2 * t, [1.0], 0.1, 50)[0]) < 1e-3
    True
    """
    if lr <= 0:
        raise ValueError("lr 必须为正")
    if n_steps < 0:
        raise ValueError("n_steps 必须 >= 0")
    theta = np.atleast_1d(np.asarray(theta0, dtype=float)).copy()
    for _ in range(n_steps):
        step = lr * np.asarray(grad(theta), dtype=float)
        theta = theta - step
        if tol > 0 and np.max(np.abs(step)) < tol:
            break
    return theta


def max_stable_learning_rate(curvature: float) -> float:
    """海森曲率为 curvature 的二次函数上，梯度下降仍能收敛的最大稳定学习率：2 / curvature。

    >>> max_stable_learning_rate(2.0)
    1.0
    """
    if curvature <= 0:
        raise ValueError("curvature 必须为正")
    return 2.0 / curvature


def gd_converges(lr: float, curvature: float) -> bool:
    """判断梯度下降在二次损失 L = 0.5 * curvature * theta^2 上是否收敛。

    每一步都会将 theta 乘以 (1 - lr * curvature)，仅当其绝对值小于 1 时迭代才收敛。

    >>> gd_converges(0.5, 2.0), gd_converges(1.5, 2.0)
    (True, False)
    """
    if lr <= 0 or curvature <= 0:
        raise ValueError("lr 与 curvature 必须均为正")
    return abs(1.0 - lr * curvature) < 1.0


# ------------------------------------------------------ 4.3 拉格朗日乘数法
def lagrange_max_product(total: float) -> tuple[float, float, float]:
    """在约束 x + y = total 下最大化乘积 x * y。

    由拉格朗日条件可得 y = lam、x = lam，因此 x = y = total / 2。
    返回：(x, y, 最大乘积)。

    >>> lagrange_max_product(10.0)
    (5.0, 5.0, 25.0)
    """
    if total < 0:
        raise ValueError("total 必须 >= 0")
    x = total / 2.0
    return x, x, x * x


def equality_constrained_quadratic(Q, c, A, b):
    """通过求解 KKT 线性方程组，在约束 A x = b 下最小化 0.5 x'Qx - c'x。

    参数：
        Q: 形状为 (n, n) 的对称正定矩阵。
        c: 形状为 (n,) 的向量。
        A: 形状为 (m, n) 的约束矩阵。
        b: 形状为 (m,) 的约束右端项向量。
    返回：
        满足 Qx - c + A'lam = 0 且 Ax = b 的元组 (x, lam)。

    >>> x, lam = equality_constrained_quadratic([[2,0],[0,2]], [0,0], [[1,1]], [1])
    >>> [round(float(v), 3) for v in x]
    [0.5, 0.5]
    """
    Q = np.atleast_2d(np.asarray(Q, dtype=float))
    c = np.asarray(c, dtype=float)
    A = np.atleast_2d(np.asarray(A, dtype=float))
    b = np.atleast_1d(np.asarray(b, dtype=float))
    n, m = Q.shape[0], A.shape[0]
    if Q.shape != (n, n) or c.shape != (n,) or A.shape[1] != n or b.shape != (m,):
        raise ValueError("输入矩阵或向量的形状不匹配")
    if not np.allclose(Q, Q.T):
        raise ValueError("Q 必须是对称矩阵")
    K = np.block([[Q, A.T], [A, np.zeros((m, m))]])
    rhs = np.concatenate([c, b])
    try:
        sol = np.linalg.solve(K, rhs)
    except np.linalg.LinAlgError as e:
        raise ValueError("KKT 方程组奇异，无法求解") from e
    return sol[:n], sol[n:]


# ------------------------------------------------------ 4.4 均值-方差优化
def _check_cov(mu, cov):
    mu = np.asarray(mu, dtype=float)
    cov = np.atleast_2d(np.asarray(cov, dtype=float))
    n = mu.shape[0] if mu.ndim == 1 else -1
    if mu.ndim != 1 or cov.shape != (n, n):
        raise ValueError("mu 的形状必须为 (n,) 且 cov 的形状必须为 (n, n)")
    if not np.allclose(cov, cov.T):
        raise ValueError("cov 必须是对称矩阵")
    if np.min(np.linalg.eigvalsh(cov)) <= 0:
        raise ValueError("cov 必须是正定矩阵")
    return mu, cov


def mean_variance_weights(mu: Sequence[float], cov, gamma: float = 1.0) -> np.ndarray:
    """无预算约束的马科维茨均值-方差权重：w* = (1/gamma) * inv(Sigma) @ mu。

    参数：
        mu: 形状为 (n,) 的预期收益率向量。
        cov: 形状为 (n, n) 的协方差矩阵。
        gamma: 风险厌恶系数（> 0）。
    返回：
        形状为 (n,) 的最优权重向量。

    >>> [round(float(w), 2) for w in mean_variance_weights([0.1], [[0.04]], 2.0)]
    [1.25]
    """
    if gamma <= 0:
        raise ValueError("gamma 必须为正")
    mu, cov = _check_cov(mu, cov)
    return np.linalg.solve(cov, mu) / gamma


def mean_variance_weights_budget(mu: Sequence[float], cov, gamma: float = 1.0) -> np.ndarray:
    """带权重之和为 1 预算约束的均值-方差权重（通过拉格朗日乘数求解）。

    w = inv(S) (mu - lam * 1) / gamma，其中 lam 的取值保证 sum(w) = 1。

    >>> [round(float(w), 2) for w in mean_variance_weights_budget([0.1, 0.1], [[0.04, 0], [0, 0.04]])]
    [0.5, 0.5]
    """
    if gamma <= 0:
        raise ValueError("gamma 必须为正")
    mu, cov = _check_cov(mu, cov)
    ones = np.ones_like(mu)
    s_mu = np.linalg.solve(cov, mu)
    s_1 = np.linalg.solve(cov, ones)
    lam = (ones @ s_mu - gamma) / (ones @ s_1)
    return (s_mu - lam * s_1) / gamma


# ------------------------------------------------------ 4.5 凸性与琴生不等式
def volatility_drag_growth(mean, sigma):
    """几何复利增长率近似：算术平均收益率 - sigma^2 / 2。

    >>> round(volatility_drag_growth(0.10, 0.20), 4)
    0.08
    """
    sigma = np.asarray(sigma, dtype=float)
    if np.any(sigma < 0):
        raise ValueError("sigma 必须 >= 0")
    out = np.asarray(mean, dtype=float) - sigma**2 / 2.0
    return float(out) if np.ndim(out) == 0 else out


def jensen_gap(f: Callable[[np.ndarray], np.ndarray], samples) -> float:
    """样本上的琴生间隙：E[f(X)] - f(E[X])。对于凸函数 f，该值非负。

    >>> jensen_gap(lambda x: x**2, [1.0, 3.0])
    1.0
    """
    x = np.asarray(samples, dtype=float)
    if x.size == 0:
        raise ValueError("samples 不能为空")
    return float(np.mean(f(x)) - f(np.mean(x)))


def round_trip_return(*returns: float) -> float:
    """将一组简单收益率复利累乘，返回总收益率。

    >>> round(round_trip_return(0.5, -0.5), 4)
    -0.25
    """
    if not returns:
        raise ValueError("至少需要提供一个收益率")
    arr = np.asarray(returns, dtype=float)
    if np.any(arr <= -1.0):
        raise ValueError("收益率必须大于 -1")
    return float(np.prod(1.0 + arr) - 1.0)
