# 📡 free trading signals — daily picks: https://194-242-56-10.sslip.io/m/gh
"""第 3 关：线性代数（万物如何联动）。

业界常用工具：numpy.linalg、scikit-learn。
本模块仅依赖 numpy。

涵盖公式：
    3.1 协方差矩阵          Sigma_ij = Cov(r_i, r_j)
    3.2 投资组合方差        var_p = w' Sigma w
    3.3 特征值与主成分分析  Sigma = Q Lambda Q'，share_k = lambda_k / sum(lambda)
    3.4 矩阵求逆与条件数    kappa = lambda_max / lambda_min
    3.5 协方差收缩          Sigma_hat = delta F + (1 - delta) S
"""
from __future__ import annotations

from typing import Tuple

import numpy as np

__all__ = [
    "covariance_matrix",
    "covariance_from_vols_corr",
    "is_positive_semidefinite",
    "portfolio_variance",
    "portfolio_volatility",
    "two_asset_volatility",
    "eigen_decomposition",
    "pca_explained_variance",
    "pca_components",
    "condition_number",
    "min_variance_weights",
    "scaled_identity_target",
    "constant_correlation_target",
    "shrink_covariance",
    "ledoit_wolf_intensity",
    "ledoit_wolf_covariance",
]


def _as_matrix(m, name: str = "matrix") -> np.ndarray:
    a = np.asarray(m, dtype=float)
    if a.ndim != 2 or a.shape[0] != a.shape[1]:
        raise ValueError(f"{name} 必须是二维方阵")
    if not np.all(np.isfinite(a)):
        raise ValueError(f"{name} 必须全部为有限数值")
    return a


def _as_vector(v, name: str = "vector") -> np.ndarray:
    a = np.asarray(v, dtype=float)
    if a.ndim != 1 or a.size == 0:
        raise ValueError(f"{name} 必须是非空的一维数组")
    if not np.all(np.isfinite(a)):
        raise ValueError(f"{name} 必须全部为有限数值")
    return a


# ---------------------------------------------------------------- 3.1 协方差矩阵
def covariance_matrix(returns, ddof: int = 1) -> np.ndarray:
    """资产收益率的样本协方差矩阵。

    参数：
        returns: 形状为 (T, N) 的数组，表示 N 个资产的 T 期观测收益率。
        ddof: 自由度调整，1 表示无偏估计（默认），0 表示直接按样本量平均。

    返回：
        形状为 (N, N) 的对称矩阵，Sigma_ij = Cov(r_i, r_j)。

    >>> covariance_matrix([[1, 2], [2, 4], [3, 6]]).round(2).tolist()
    [[1.0, 2.0], [2.0, 4.0]]
    """
    r = np.asarray(returns, dtype=float)
    if r.ndim != 2:
        raise ValueError("returns 必须是形状为 (T, N) 的二维数组")
    if r.shape[0] - ddof < 1:
        raise ValueError("观测期数必须大于 ddof")
    if not np.all(np.isfinite(r)):
        raise ValueError("returns 必须全部为有限数值")
    x = r - r.mean(axis=0)
    return x.T @ x / (r.shape[0] - ddof)


def covariance_from_vols_corr(vols, corr) -> np.ndarray:
    """由波动率向量与相关系数矩阵构建协方差矩阵：Sigma = D R D。

    >>> covariance_from_vols_corr([0.2, 0.2], [[1, 0.5], [0.5, 1]]).round(4).tolist()
    [[0.04, 0.02], [0.02, 0.04]]
    """
    v = _as_vector(vols, "vols")
    c = _as_matrix(corr, "corr")
    if c.shape[0] != v.size:
        raise ValueError("vols 与 corr 的维度不匹配")
    if np.any(v < 0):
        raise ValueError("波动率必须非负")
    if np.any(np.abs(c) > 1 + 1e-12) or not np.allclose(c, c.T):
        raise ValueError("corr 必须是对称矩阵且元素位于 [-1, 1] 范围内")
    return c * np.outer(v, v)


def is_positive_semidefinite(sigma, tol: float = 1e-10) -> bool:
    """若对称矩阵不存在小于 -tol 的特征值，则返回 True。

    合法的协方差矩阵必须通过该检验：因为 w' Sigma w 表示方差，不能为负。

    >>> is_positive_semidefinite([[1, 0.5], [0.5, 1]])
    True
    >>> is_positive_semidefinite([[1, 2], [2, 1]])
    False
    """
    s = _as_matrix(sigma, "sigma")
    if not np.allclose(s, s.T, atol=1e-10):
        return False
    return bool(np.linalg.eigvalsh(s).min() >= -tol)


# ---------------------------------------------------------------- 3.2 投资组合方差
def portfolio_variance(weights, sigma) -> float:
    """投资组合方差：w' Sigma w。

    >>> round(portfolio_variance([0.5, 0.5], [[0.04, 0.02], [0.02, 0.04]]), 4)
    0.03
    """
    w = _as_vector(weights, "weights")
    s = _as_matrix(sigma, "sigma")
    if s.shape[0] != w.size:
        raise ValueError("weights 与 sigma 的维度不匹配")
    var = float(w @ s @ w)
    if var < -1e-12:
        raise ValueError("sigma 不是半正定矩阵")
    return max(var, 0.0)


def portfolio_volatility(weights, sigma) -> float:
    """投资组合波动率：sqrt(w' Sigma w)。

    >>> round(portfolio_volatility([0.5, 0.5], [[0.04, 0.02], [0.02, 0.04]]), 3)
    0.173
    """
    return float(np.sqrt(portfolio_variance(weights, sigma)))


def two_asset_volatility(w1: float, vol1: float, vol2: float, rho: float) -> float:
    """权重分别为 w1 与 1 - w1 的两资产投资组合波动率。

    >>> round(two_asset_volatility(0.5, 0.2, 0.2, 0.5), 3)
    0.173
    """
    if vol1 < 0 or vol2 < 0:
        raise ValueError("波动率必须非负")
    if not -1 <= rho <= 1:
        raise ValueError("rho 必须在 [-1, 1] 范围内")
    w2 = 1.0 - w1
    var = (w1 * vol1) ** 2 + (w2 * vol2) ** 2 + 2 * w1 * w2 * rho * vol1 * vol2
    return float(np.sqrt(max(var, 0.0)))


# ---------------------------------------------------------------- 3.3 特征值与主成分分析
def eigen_decomposition(sigma) -> Tuple[np.ndarray, np.ndarray]:
    """计算对称矩阵的特征值（降序排列）与对应特征向量（按列排列）。

    满足 Sigma = Q diag(lam) Q'。

    >>> lam, q = eigen_decomposition([[2, 0], [0, 1]])
    >>> lam.tolist()
    [2.0, 1.0]
    """
    s = _as_matrix(sigma, "sigma")
    if not np.allclose(s, s.T, atol=1e-10):
        raise ValueError("sigma 必须是对称矩阵")
    lam, q = np.linalg.eigh(s)
    order = np.argsort(lam)[::-1]
    return lam[order], q[:, order]


def pca_explained_variance(sigma) -> np.ndarray:
    """各主成分解释的总方差占比：lambda_k / sum(lambda)。

    >>> pca_explained_variance([[1, 0.5], [0.5, 1]]).round(2).tolist()
    [0.75, 0.25]
    """
    lam, _ = eigen_decomposition(sigma)
    lam = np.clip(lam, 0.0, None)
    total = lam.sum()
    if total <= 0:
        raise ValueError("总方差必须为正")
    return lam / total


def pca_components(sigma, k: int = 1) -> Tuple[np.ndarray, np.ndarray]:
    """提取前 k 个主成分，返回 (shares, loadings)。

    loadings 形状为 (N, k)；每列符号已固定为列元素之和 >= 0。

    >>> shares, load = pca_components([[1, 0.5], [0.5, 1]], 1)
    >>> round(float(shares[0]), 2)
    0.75
    """
    lam, q = eigen_decomposition(sigma)
    n = lam.size
    if not 1 <= k <= n:
        raise ValueError("k 必须在 1 到 N 之间")
    shares = pca_explained_variance(sigma)[:k]
    load = q[:, :k].copy()
    for j in range(k):
        if load[:, j].sum() < 0:
            load[:, j] = -load[:, j]
    return shares, load


# ---------------------------------------------------------------- 3.4 矩阵求逆与条件数
def condition_number(sigma) -> float:
    """对称矩阵的条件数：kappa = lambda_max / lambda_min。

    若矩阵奇异则返回 inf。较大的 kappa 意味着求逆会将数据中的微小误差放大约 kappa 倍。

    >>> round(condition_number([[1, 0.99], [0.99, 1]]), 1)
    199.0
    """
    lam = np.linalg.eigvalsh(_as_matrix(sigma, "sigma"))
    lo, hi = lam.min(), lam.max()
    if hi <= 0:
        raise ValueError("矩阵必须至少包含一个正特征值")
    if lo <= 1e-12 * hi:
        return float("inf")
    return float(hi / lo)


def min_variance_weights(sigma) -> np.ndarray:
    """满仓最小方差组合权重：Sigma^-1 1 / (1' Sigma^-1 1)。

    当 Sigma 病态（条件数过大）时，这类未经收缩的原始优化权重会剧烈发散。

    >>> min_variance_weights([[0.04, 0], [0, 0.04]]).tolist()
    [0.5, 0.5]
    """
    s = _as_matrix(sigma, "sigma")
    if not np.isfinite(condition_number(s)):
        raise ValueError("sigma 是奇异矩阵")
    x = np.linalg.solve(s, np.ones(s.shape[0]))
    return x / x.sum()


# ---------------------------------------------------------------- 3.5 协方差收缩
def scaled_identity_target(sample) -> np.ndarray:
    """收缩目标矩阵 F = 平均方差 * 单位矩阵（Ledoit-Wolf 2004 目标）。

    >>> scaled_identity_target([[2, 1], [1, 4]]).tolist()
    [[3.0, 0.0], [0.0, 3.0]]
    """
    s = _as_matrix(sample, "sample")
    return np.eye(s.shape[0]) * np.trace(s) / s.shape[0]


def constant_correlation_target(sample) -> np.ndarray:
    """恒定相关系数目标矩阵 F：对角线保留样本方差，所有资产对使用平均相关系数。

    >>> constant_correlation_target([[1, 0.2], [0.2, 1]]).round(2).tolist()
    [[1.0, 0.2], [0.2, 1.0]]
    """
    s = _as_matrix(sample, "sample")
    n = s.shape[0]
    sd = np.sqrt(np.diag(s))
    if np.any(sd <= 0):
        raise ValueError("方差必须为正")
    corr = s / np.outer(sd, sd)
    if n == 1:
        return s.copy()
    rbar = (corr.sum() - n) / (n * (n - 1))
    f = rbar * np.outer(sd, sd)
    np.fill_diagonal(f, np.diag(s))
    return f


def shrink_covariance(sample, target, delta: float) -> np.ndarray:
    """协方差收缩估计：Sigma_hat = delta F + (1 - delta) S。

    >>> shrink_covariance([[1, 0.8], [0.8, 1]], [[1, 0], [0, 1]], 0.5).tolist()
    [[1.0, 0.4], [0.4, 1.0]]
    """
    s = _as_matrix(sample, "sample")
    f = _as_matrix(target, "target")
    if s.shape != f.shape:
        raise ValueError("sample 与 target 的形状不一致")
    if not 0.0 <= delta <= 1.0:
        raise ValueError("delta 必须在 [0, 1] 范围内")
    return delta * f + (1.0 - delta) * s


def ledoit_wolf_intensity(returns) -> float:
    """Ledoit-Wolf (2004) 向缩放单位阵收缩的最优收缩强度。

    基于 (T, N) 收益率矩阵计算，返回 [0, 1] 范围内的 delta。
    当观测期数相对资产数量较少时，delta 更大。

    >>> import numpy as np
    >>> x = np.random.default_rng(0).normal(size=(30, 10))
    >>> 0.0 <= ledoit_wolf_intensity(x) <= 1.0
    True
    """
    r = np.asarray(returns, dtype=float)
    if r.ndim != 2 or r.shape[0] < 2:
        raise ValueError("returns 必须是至少包含 2 行的二维数组")
    if not np.all(np.isfinite(r)):
        raise ValueError("returns 必须全部为有限数值")
    t, n = r.shape
    x = r - r.mean(axis=0)
    s = x.T @ x / t
    mu = np.trace(s) / n
    d2 = np.sum((s - mu * np.eye(n)) ** 2) / n
    x2 = x ** 2
    b2 = (np.sum(x2.T @ x2) / t - np.sum(s ** 2)) / (n * t)
    b2 = min(b2, d2)
    if d2 <= 0:
        return 1.0
    return float(np.clip(b2 / d2, 0.0, 1.0))


def ledoit_wolf_covariance(returns) -> Tuple[np.ndarray, float]:
    """计算 Ledoit-Wolf 收缩协方差矩阵（向缩放单位阵收缩）及其收缩强度 delta。

    >>> import numpy as np
    >>> x = np.random.default_rng(0).normal(size=(30, 10))
    >>> sig, delta = ledoit_wolf_covariance(x)
    >>> sig.shape
    (10, 10)
    """
    r = np.asarray(returns, dtype=float)
    delta = ledoit_wolf_intensity(r)
    s = covariance_matrix(r, ddof=0)
    return shrink_covariance(s, scaled_identity_target(s), delta), delta
