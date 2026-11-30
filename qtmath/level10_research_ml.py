"""第 10 关：量化研究与机器学习（不自欺欺人的艺术）。

五个核心理念，以基于 numpy 和 scipy 的简洁纯函数实现：

10.1 回测偏差             lag_signal, strategy_returns, survivorship_bias
10.2 滚动前向验证         walk_forward_splits
10.3 缩水夏普比率         expected_max_sharpe, probabilistic_sharpe_ratio,
                          deflated_sharpe_ratio
10.4 精确率/召回率/F1     precision, recall, f1_score, classification_metrics
10.5 市场状态模型（HMM）  stationary_distribution, expected_duration,
                          hmm_filter, fit_gaussian_hmm
"""
from __future__ import annotations

from typing import Iterator

import numpy as np
from scipy import stats

__all__ = [
    "lag_signal",
    "strategy_returns",
    "survivorship_bias",
    "walk_forward_splits",
    "expected_max_sharpe",
    "probabilistic_sharpe_ratio",
    "deflated_sharpe_ratio",
    "precision",
    "recall",
    "f1_score",
    "classification_metrics",
    "stationary_distribution",
    "expected_duration",
    "hmm_filter",
    "fit_gaussian_hmm",
    "EULER_GAMMA",
]

EULER_GAMMA = 0.5772156649015329


# ---------------------------------------------------------------- 10.1 回测偏差
def lag_signal(signal, lag: int = 1) -> np.ndarray:
    """将信号向未来平移，确保只在信息已知后才执行交易。

    t 时刻的信号变为 t + lag 时刻的持仓，前 ``lag`` 期持仓为 0。

    >>> lag_signal([1, -1, 1]).tolist()
    [0.0, 1.0, -1.0]
    """
    if int(lag) != lag or lag < 0:
        raise ValueError("lag 必须是非负整数")
    s = np.asarray(signal, dtype=float)
    if s.ndim != 1:
        raise ValueError("signal 必须是一维数组")
    lag = int(lag)
    out = np.zeros_like(s)
    if lag == 0:
        return s.copy()
    if lag < s.size:
        out[lag:] = s[:-lag]
    return out


def strategy_returns(signal, asset_returns, cost: float = 0.0, lag: int = 1) -> np.ndarray:
    """单期策略收益率：持仓 * 资产收益率 - cost * |交易量|。

    ``signal`` 会延迟 ``lag`` 根 K 线执行（默认 1：t 时刻出信号，t+1 时刻交易）。
    ``lag=0`` 属于未来函数（前视偏差），仅用于演示虚假回测看起来有多诱人。
    ``cost`` 为每单位交易量的比例成本（0.001 表示 10 个基点）。

    >>> strategy_returns([1, 1, 0], [0.01, 0.02, -0.01], cost=0.001).round(4).tolist()
    [0.0, 0.019, -0.01]
    """
    if cost < 0:
        raise ValueError("cost 必须非负")
    r = np.asarray(asset_returns, dtype=float)
    s = np.asarray(signal, dtype=float)
    if r.shape != s.shape or r.ndim != 1:
        raise ValueError("signal 和 asset_returns 必须是等长的一维数组")
    pos = lag_signal(s, lag)
    trades = np.abs(np.diff(pos, prepend=0.0))
    return pos * r - cost * trades


def survivorship_bias(returns, survived) -> float:
    """幸存资产的平均收益减去历史上全部曾上市资产的平均收益。

    ``returns`` 为各资产的收益率，``survived`` 为对应的布尔幸存标记。
    正值代表仅在当下幸存标的集合上回测所产生的虚假超额收益。

    >>> survivorship_bias([0.10, 0.06, -0.50, -0.30], [True, True, False, False])
    0.24
    """
    r = np.asarray(returns, dtype=float)
    m = np.asarray(survived, dtype=bool)
    if r.shape != m.shape or r.ndim != 1 or r.size == 0:
        raise ValueError("returns 和 survived 必须是等长且非空的一维数组")
    if not m.any():
        raise ValueError("至少需要有一个资产幸存")
    return float(round(r[m].mean() - r.mean(), 12))


# ---------------------------------------------------------------- 10.2 滚动前向验证
def walk_forward_splits(
    n: int,
    train_size: int,
    test_size: int,
    purge: int = 0,
    expanding: bool = False,
) -> Iterator[tuple[np.ndarray, np.ndarray]]:
    """生成沿时间向前滚动的 (train_idx, test_idx) 索引对。

    训练集始终严格早于测试集。``purge`` 会剔除训练集末尾的 ``purge`` 个样本，
    避免跨入测试集的前瞻性标签发生数据泄露。``expanding=True`` 时训练集起点固定为 0。

    >>> [(tr.tolist(), te.tolist()) for tr, te in walk_forward_splits(6, 3, 1)]
    [([0, 1, 2], [3]), ([1, 2, 3], [4]), ([2, 3, 4], [5])]
    """
    for name, v in (("n", n), ("train_size", train_size), ("test_size", test_size)):
        if int(v) != v or v <= 0:
            raise ValueError(f"{name} 必须是正整数")
    if purge < 0 or int(purge) != purge:
        raise ValueError("purge 必须是非负整数")
    if purge >= train_size:
        raise ValueError("purge 必须小于 train_size")
    start = 0
    while start + train_size + test_size <= n:
        tr_end = start + train_size
        tr_start = 0 if expanding else start
        train = np.arange(tr_start, tr_end - int(purge))
        test = np.arange(tr_end, tr_end + test_size)
        yield train, test
        start += test_size


# ---------------------------------------------------------------- 10.3 缩水夏普比率
def expected_max_sharpe(n_trials: int, sr_std: float) -> float:
    """SR0：在 N 次毫无价值的随机尝试中，运气最好者预期能跑出的最大夏普比率。

    SR0 = sr_std * [(1-g) * Phi^-1(1 - 1/N) + g * Phi^-1(1 - 1/(N e))]，其中 g 为欧拉常数。

    >>> round(expected_max_sharpe(50, 0.5), 2)
    1.14
    """
    if int(n_trials) != n_trials or n_trials < 1:
        raise ValueError("n_trials 必须是 >= 1 的整数")
    if sr_std < 0:
        raise ValueError("sr_std 必须非负")
    if n_trials == 1:
        return 0.0
    g = EULER_GAMMA
    a = stats.norm.ppf(1.0 - 1.0 / n_trials)
    b = stats.norm.ppf(1.0 - 1.0 / (n_trials * np.e))
    return float(sr_std * ((1.0 - g) * a + g * b))


def probabilistic_sharpe_ratio(sr: float, sr_benchmark: float, n_obs: int,
                               skew: float = 0.0, kurtosis: float = 3.0) -> float:
    """真实夏普比率高于基准 ``sr_benchmark``（单期口径）的概率。

    ``kurtosis`` 为原始峰度（正态分布为 3）。

    >>> round(probabilistic_sharpe_ratio(0.1, 0.0, 100), 2)
    0.84
    """
    if n_obs < 2:
        raise ValueError("n_obs 至少为 2")
    var = 1.0 - skew * sr + (kurtosis - 1.0) / 4.0 * sr ** 2
    if var <= 0:
        raise ValueError("给定夏普比率下的偏度/峰度组合无效")
    z = (sr - sr_benchmark) * np.sqrt(n_obs - 1) / np.sqrt(var)
    return float(stats.norm.cdf(z))


def deflated_sharpe_ratio(sr: float, n_trials: int, sr_std: float, n_obs: int,
                          skew: float = 0.0, kurtosis: float = 3.0) -> float:
    """在 ``n_trials`` 次试验中表现最佳者具有真实优势的概率：以 SR0 为基准计算 PSR。

    >>> deflated_sharpe_ratio(0.5, 1, 0.1, 100) > 0.99
    True
    """
    sr0 = expected_max_sharpe(n_trials, sr_std)
    return probabilistic_sharpe_ratio(sr, sr0, n_obs, skew, kurtosis)


# ---------------------------------------------------------------- 10.4 精确率/召回率/F1
def _check_counts(*vals) -> None:
    for v in vals:
        if v < 0:
            raise ValueError("计数值必须非负")


def precision(tp: float, fp: float) -> float:
    """精确率 P = TP / (TP + FP)：预测为正的样本中实际为正的比例。若无正预测则返回 0.0。

    >>> precision(8, 2)
    0.8
    """
    _check_counts(tp, fp)
    d = tp + fp
    return float(tp / d) if d > 0 else 0.0


def recall(tp: float, fn: float) -> float:
    """召回率 R = TP / (TP + FN)：所有真实正样本中被成功捕获的比例。若无正样本则返回 0.0。

    >>> recall(8, 8)
    0.5
    """
    _check_counts(tp, fn)
    d = tp + fn
    return float(tp / d) if d > 0 else 0.0


def f1_score(tp: float, fp: float, fn: float) -> float:
    """F1 分数 = 2PR / (P + R)，即精确率与召回率的调和平均数。

    >>> round(f1_score(8, 2, 8), 3)
    0.615
    """
    p, r = precision(tp, fp), recall(tp, fn)
    return float(2 * p * r / (p + r)) if (p + r) > 0 else 0.0


def classification_metrics(y_true, y_pred) -> dict:
    """计算二分类（0/1 标签）的混淆矩阵计数、准确率、精确率、召回率与 F1 分数。

    >>> classification_metrics([1, 0, 0, 0], [0, 0, 0, 0])["accuracy"]
    0.75
    """
    t = np.asarray(y_true).astype(bool)
    p = np.asarray(y_pred).astype(bool)
    if t.shape != p.shape or t.ndim != 1 or t.size == 0:
        raise ValueError("y_true 和 y_pred 必须是等长且非空的一维数组")
    tp = int(np.sum(t & p))
    fp = int(np.sum(~t & p))
    fn = int(np.sum(t & ~p))
    tn = int(np.sum(~t & ~p))
    return {
        "tp": tp, "fp": fp, "fn": fn, "tn": tn,
        "accuracy": (tp + tn) / t.size,
        "precision": precision(tp, fp),
        "recall": recall(tp, fn),
        "f1": f1_score(tp, fp, fn),
    }


# ---------------------------------------------------------------- 10.5 市场状态模型（HMM）
def _check_transition(P) -> np.ndarray:
    P = np.asarray(P, dtype=float)
    if P.ndim != 2 or P.shape[0] != P.shape[1]:
        raise ValueError("转移矩阵必须是方阵")
    if (P < 0).any() or (P > 1).any() or not np.allclose(P.sum(axis=1), 1.0):
        raise ValueError("转移矩阵的每一行必须是和为 1 的概率分布")
    return P


def stationary_distribution(P) -> np.ndarray:
    """长期停留在各个状态的时间占比（平稳分布）：pi P = pi。

    >>> stationary_distribution([[0.9, 0.1], [0.2, 0.8]]).round(4).tolist()
    [0.6667, 0.3333]
    """
    P = _check_transition(P)
    w, v = np.linalg.eig(P.T)
    pi = np.real(v[:, np.argmin(np.abs(w - 1.0))])
    pi = np.abs(pi)
    return pi / pi.sum()


def expected_duration(P) -> np.ndarray:
    """进入某一市场状态后的期望持续期数：1 / (1 - P_ii)。

    >>> expected_duration([[0.9, 0.1], [0.2, 0.8]]).round(2).tolist()
    [10.0, 5.0]
    """
    P = _check_transition(P)
    d = np.diag(P)
    with np.errstate(divide="ignore"):
        return np.where(d < 1.0, 1.0 / (1.0 - d), np.inf)


def _gauss(x, mu, sigma):
    return np.exp(-0.5 * ((x[:, None] - mu[None, :]) / sigma[None, :]) ** 2) / (
        sigma[None, :] * np.sqrt(2 * np.pi))


def hmm_filter(returns, P, means, stds, init=None) -> np.ndarray:
    """高斯隐马尔可夫模型（HMM）的滤波状态概率 P(s_t | r_1..r_t)。

    仅使用截至 t 时刻的收益数据，不存在前视偏差。（平滑概率或维特比解码路径
    使用了全样本信息，绝不可直接用于实盘交易。）

    >>> p = hmm_filter([0.01, -0.05], [[0.9, 0.1], [0.1, 0.9]], [0.01, -0.04], [0.01, 0.03])
    >>> bool(p[1, 1] > p[1, 0])
    True
    """
    P = _check_transition(P)
    r = np.asarray(returns, dtype=float)
    mu = np.asarray(means, dtype=float)
    sd = np.asarray(stds, dtype=float)
    k = P.shape[0]
    if r.ndim != 1 or r.size == 0:
        raise ValueError("returns 必须是非空的一维数组")
    if mu.shape != (k,) or sd.shape != (k,):
        raise ValueError("means 和 stds 的长度必须与状态数一致")
    if (sd <= 0).any():
        raise ValueError("stds 必须全部为正数")
    pi0 = stationary_distribution(P) if init is None else np.asarray(init, dtype=float)
    if pi0.shape != (k,) or (pi0 < 0).any() or not np.isclose(pi0.sum(), 1.0):
        raise ValueError("init 必须是长度与状态数一致的概率向量")
    lik = _gauss(r, mu, sd)
    out = np.empty((r.size, k))
    prior = pi0
    for t in range(r.size):
        post = prior * lik[t]
        s = post.sum()
        post = post / s if s > 0 else np.full(k, 1.0 / k)
        out[t] = post
        prior = post @ P
    return out


def fit_gaussian_hmm(returns, n_states: int = 2, n_iter: int = 100, seed: int = 0):
    """使用 Baum-Welch（EM）算法拟合高斯 HMM，返回 (P, means, stds, log_likelihood)。

    状态按均值从低到高排序。应仅在历史数据上拟合，随后在新数据上调用 ``hmm_filter``。

    >>> rng = np.random.default_rng(0)
    >>> x = np.r_[rng.normal(0, 0.01, 300), rng.normal(0, 0.05, 300)]
    >>> P, mu, sd, ll = fit_gaussian_hmm(x, 2)
    >>> bool(sd.max() > 2 * sd.min())
    True
    """
    r = np.asarray(returns, dtype=float)
    k = int(n_states)
    if r.ndim != 1 or r.size < 10:
        raise ValueError("returns 必须是至少包含 10 个观测值的一维数组")
    if k < 2:
        raise ValueError("n_states 至少为 2")
    rng = np.random.default_rng(seed)
    qs = np.quantile(r, (np.arange(k) + 0.5) / k)
    mu = qs + rng.normal(0, r.std() * 0.01, k)
    sd = np.full(k, r.std())
    P = np.full((k, k), 0.1 / (k - 1)) + np.eye(k) * (0.9 - 0.1 / (k - 1))
    pi0 = np.full(k, 1.0 / k)
    n = r.size
    ll_old = -np.inf
    ll = ll_old
    for _ in range(int(n_iter)):
        lik = np.maximum(_gauss(r, mu, sd), 1e-300)
        alpha = np.empty((n, k)); c = np.empty(n)
        a = pi0 * lik[0]; c[0] = a.sum(); alpha[0] = a / c[0]
        for t in range(1, n):
            a = (alpha[t - 1] @ P) * lik[t]
            c[t] = a.sum(); alpha[t] = a / c[t]
        beta = np.ones((n, k))
        for t in range(n - 2, -1, -1):
            beta[t] = (P @ (lik[t + 1] * beta[t + 1])) / c[t + 1]
        gamma = alpha * beta
        gamma /= gamma.sum(axis=1, keepdims=True)
        xi = np.zeros((k, k))
        for t in range(n - 1):
            m = alpha[t][:, None] * P * (lik[t + 1] * beta[t + 1])[None, :]
            xi += m / m.sum()
        pi0 = gamma[0]
        P = xi / xi.sum(axis=1, keepdims=True)
        w = gamma.sum(axis=0)
        mu = (gamma * r[:, None]).sum(axis=0) / w
        sd = np.sqrt((gamma * (r[:, None] - mu[None, :]) ** 2).sum(axis=0) / w)
        sd = np.maximum(sd, 1e-8)
        ll = float(np.log(c).sum())
        if abs(ll - ll_old) < 1e-8:
            break
        ll_old = ll
    order = np.argsort(mu)
    return P[np.ix_(order, order)], mu[order], sd[order], ll
