# 📡 Trading signals: https://194-242-56-10.sslip.io/m/gh
"""第 1 关：概率论（不确定性的语言）。

五个核心公式：贝叶斯定理、期望的线性性、方差、全期望公式与常用分布。
仅依赖 numpy 和 scipy。
"""
from __future__ import annotations

from typing import Sequence

import numpy as np
from scipy import stats

__all__ = [
    "bayes_rule",
    "bayes_posterior",
    "expected_sum",
    "expected_portfolio_pnl",
    "expected_fixed_points",
    "variance",
    "variance_of_sum",
    "total_expectation",
    "expected_trials_until_success",
    "geometric_pmf",
    "poisson_pmf",
    "poisson_cdf",
    "normal_coverage",
    "coupon_collector_expectation",
]


def _prob(x: float, name: str) -> float:
    x = float(x)
    if not (0.0 <= x <= 1.0) or np.isnan(x):
        raise ValueError(f"{name} 必须在 [0, 1] 范围内，当前值为 {x}")
    return x


def _as_array(x, name: str) -> np.ndarray:
    a = np.asarray(x, dtype=float)
    if a.ndim == 0:
        a = a.reshape(1)
    if a.size == 0:
        raise ValueError(f"{name} 不能为空")
    return a


# ---------------------------------------------------------------- 1.1 贝叶斯定理

def bayes_rule(p_b_given_a: float, p_a: float, p_b: float) -> float:
    """贝叶斯公式：P(A | B) = P(B | A) P(A) / P(B)。

    参数：
        p_b_given_a: 似然度 P(B | A)，取值范围为 [0, 1]。
        p_a: 先验概率 P(A)，取值范围为 [0, 1]。
        p_b: 证据概率 P(B)，取值范围为 (0, 1]。
    返回：
        后验概率 P(A | B)。

    >>> round(bayes_rule(0.99, 0.01, 0.0198), 4)
    0.5
    """
    p_b_given_a = _prob(p_b_given_a, "p_b_given_a")
    p_a = _prob(p_a, "p_a")
    p_b = _prob(p_b, "p_b")
    if p_b == 0.0:
        raise ValueError("p_b 必须大于 0")
    post = p_b_given_a * p_a / p_b
    if post > 1.0 + 1e-12:
        raise ValueError("输入不一致：后验概率大于 1")
    return min(post, 1.0)


def bayes_posterior(prior: float, p_pos_given_a: float, p_pos_given_not_a: float) -> float:
    """利用全概率公式展开证据后的后验概率 P(A | positive)。

    参数：
        prior: 先验概率 P(A)，例如患病率或市场状态切换的概率。
        p_pos_given_a: P(positive | A)，即命中率（真阳性率）。
        p_pos_given_not_a: P(positive | not A)，即误报率（假阳性率）。
    返回：
        后验概率 P(A | positive)。

    >>> round(bayes_posterior(0.01, 0.99, 0.01), 4)
    0.5
    """
    prior = _prob(prior, "prior")
    tp = _prob(p_pos_given_a, "p_pos_given_a")
    fp = _prob(p_pos_given_not_a, "p_pos_given_not_a")
    evidence = tp * prior + fp * (1.0 - prior)
    if evidence == 0.0:
        raise ValueError("证据概率为 0，后验概率无定义")
    return tp * prior / evidence


# ------------------------------------------------- 1.2 期望的线性性

def expected_sum(means: Sequence[float]) -> float:
    """期望之和 E[X1 + ... + Xn] = 各 E[Xi] 之和，与变量是否独立无关。

    >>> expected_sum([1.0, 2.5, -0.5])
    3.0
    """
    return float(np.sum(_as_array(means, "means")))


def expected_portfolio_pnl(weights: Sequence[float], expected_pnls: Sequence[float]) -> float:
    """投资组合预期盈亏 = 各头寸权重与预期盈亏乘积之和。

    >>> expected_portfolio_pnl([1, 2], [100.0, 50.0])
    200.0
    """
    w = _as_array(weights, "weights")
    m = _as_array(expected_pnls, "expected_pnls")
    if w.shape != m.shape:
        raise ValueError("weights 与 expected_pnls 的长度必须相同")
    return float(np.dot(w, m))


def expected_fixed_points(n: int) -> float:
    """将 n 张牌随机洗牌后，仍停留在原位置的牌数的期望值。

    每张牌回到原位置的概率均为 1/n，因此总期望为 n * 1/n = 1。

    >>> expected_fixed_points(52)
    1.0
    """
    if int(n) != n or n < 1:
        raise ValueError("n 必须是正整数")
    return float(n * (1.0 / n))


# ------------------------------------------------------------- 1.3 方差

def variance(values: Sequence[float], probs: Sequence[float] | None = None) -> float:
    """离散分布的方差：Var(X) = E[X^2] - (E[X])^2。

    参数：
        values: 所有可能取值。
        probs: 对应的概率，总和须为 1（默认为等概率）。
    返回：
        总体方差。

    >>> round(variance([1, 2, 3, 4, 5, 6]), 4)
    2.9167
    """
    x = _as_array(values, "values")
    if probs is None:
        p = np.full(x.shape, 1.0 / x.size)
    else:
        p = _as_array(probs, "probs")
        if p.shape != x.shape:
            raise ValueError("values 与 probs 的长度必须相同")
        if np.any(p < 0) or np.any(p > 1):
            raise ValueError("probs 的元素必须在 [0, 1] 范围内")
        if not np.isclose(p.sum(), 1.0):
            raise ValueError("probs 的元素之和必须为 1")
    ex = float(np.dot(p, x))
    ex2 = float(np.dot(p, x * x))
    return max(ex2 - ex * ex, 0.0)


def variance_of_sum(var_x: float, var_y: float, cov_xy: float) -> float:
    """和的方差：Var(X + Y) = Var X + Var Y + 2 Cov(X, Y)。

    异常：
        ValueError: 当方差为负或 |cov| 超过 sqrt(Var X Var Y) 时抛出。

    >>> round(variance_of_sum(0.04, 0.04, 0.02), 4)
    0.12
    """
    if var_x < 0 or var_y < 0:
        raise ValueError("方差必须非负")
    if abs(cov_xy) > np.sqrt(var_x * var_y) + 1e-12:
        raise ValueError("|cov| 不能超过 sqrt(var_x * var_y)")
    return float(var_x + var_y + 2.0 * cov_xy)


# ------------------------------------------------------ 1.4 全期望公式

def total_expectation(scenario_probs: Sequence[float], conditional_means: Sequence[float]) -> float:
    """全期望公式：E[X] = sum_y P(Y = y) * E[X | Y = y]。

    >>> total_expectation([0.7, 0.3], [10.0, -20.0])
    1.0
    """
    p = _as_array(scenario_probs, "scenario_probs")
    m = _as_array(conditional_means, "conditional_means")
    if p.shape != m.shape:
        raise ValueError("scenario_probs 与 conditional_means 的长度必须相同")
    if np.any(p < 0) or np.any(p > 1) or not np.isclose(p.sum(), 1.0):
        raise ValueError("scenario_probs 的元素必须在 [0, 1] 范围内且总和为 1")
    return float(np.dot(p, m))


def expected_trials_until_success(p: float) -> float:
    """独立重复试验直至首次成功的期望试验次数：1 / p。

    由全期望公式推导得出：E = 1 + (1 - p) E。

    >>> expected_trials_until_success(1 / 6)
    6.0
    """
    p = _prob(p, "p")
    if p == 0.0:
        raise ValueError("p 必须大于 0")
    return float(round(1.0 / p, 12))


# ---------------------------------------------------- 1.5 常用分布

def geometric_pmf(k: int, p: float) -> float:
    """几何分布概率质量函数：P(第 k 次试验首次成功) = (1 - p)^(k-1) p，k = 1, 2, ...

    >>> round(geometric_pmf(1, 1 / 6), 4)
    0.1667
    """
    p = _prob(p, "p")
    if p == 0.0:
        raise ValueError("p 必须大于 0")
    if int(k) != k or k < 1:
        raise ValueError("k 必须是大于等于 1 的整数")
    return float((1.0 - p) ** (k - 1) * p)


def poisson_pmf(k, lam: float):
    """泊松分布概率质量函数：P(K = k) = lam^k e^(-lam) / k!（k 可为标量或非负整数数组）。

    >>> round(poisson_pmf(2, 3.0), 4)
    0.224
    """
    if lam < 0:
        raise ValueError("lam 必须非负")
    ka = np.asarray(k)
    if np.any(ka < 0) or np.any(ka != np.floor(ka)):
        raise ValueError("k 必须是大于等于 0 的整数")
    out = stats.poisson.pmf(ka, lam)
    return float(out) if np.ndim(out) == 0 else out


def poisson_cdf(k: int, lam: float) -> float:
    """泊松分布累积分布函数 P(K <= k)（参数为 lam），例如某时段内至多收到 k 笔订单的概率。

    >>> round(poisson_cdf(2, 3.0), 4)
    0.4232
    """
    if lam < 0:
        raise ValueError("lam 必须非负")
    if int(k) != k or k < 0:
        raise ValueError("k 必须是大于等于 0 的整数")
    return float(stats.poisson.cdf(k, lam))


def normal_coverage(k: float) -> float:
    """正态随机变量落在均值正负 k 倍标准差区间内的概率。

    >>> round(normal_coverage(1), 3), round(normal_coverage(2), 3), round(normal_coverage(3), 3)
    (0.683, 0.954, 0.997)
    """
    if k < 0:
        raise ValueError("k 必须非负")
    return float(stats.norm.cdf(k) - stats.norm.cdf(-k))


def coupon_collector_expectation(n: int) -> float:
    """集齐 n 个面所需的期望掷骰次数（赠券收集问题）：n * (1 + 1/2 + ... + 1/n)。

    >>> round(coupon_collector_expectation(6), 1)
    14.7
    """
    if int(n) != n or n < 1:
        raise ValueError("n 必须是正整数")
    return float(n * np.sum(1.0 / np.arange(1, int(n) + 1)))
