# 📡 Signals → https://194-242-56-10.sslip.io/m/gh
"""第 9 关：市场微观结构与执行（优势是如何流失的）。

涵盖买卖价差与中间价、盘口不平衡、平方根市场冲击、VWAP/TWAP/执行落差，
以及 Avellaneda-Stoikov 做市报价模型。仅依赖 numpy。
"""
from __future__ import annotations

import numpy as np

__all__ = [
    "mid_price",
    "spread_bps",
    "half_spread_cost_bps",
    "book_imbalance",
    "weighted_mid",
    "sqrt_impact",
    "vwap",
    "twap",
    "implementation_shortfall",
    "reservation_price",
    "optimal_spread",
    "as_quotes",
]


def _arr(x, name: str) -> np.ndarray:
    a = np.asarray(x, dtype=float)
    if not np.all(np.isfinite(a)):
        raise ValueError(f"{name} 必须全部为有限数值")
    return a


def mid_price(bid, ask):
    """中间价 (bid + ask) / 2。

    >>> float(mid_price(99.98, 100.02))
    100.0
    """
    b, a = _arr(bid, "bid"), _arr(ask, "ask")
    if np.any(b <= 0) or np.any(a <= 0):
        raise ValueError("价格必须为正数")
    if np.any(a < b):
        raise ValueError("卖一价 ask 必须 >= 买一价 bid")
    return (b + a) / 2.0


def spread_bps(bid, ask):
    """以中间价的基点（bps）表示的报价价差：(ask - bid) / mid * 1e4。

    >>> round(float(spread_bps(99.98, 100.02)), 6)
    4.0
    """
    m = mid_price(bid, ask)
    return (_arr(ask, "ask") - _arr(bid, "bid")) / m * 1e4


def half_spread_cost_bps(bid, ask):
    """单次穿越价差的成本（半价差），单位为基点（bps）。

    一次完整往返交易（在卖一价买入、在买一价卖出）需付出完整价差。

    >>> round(float(half_spread_cost_bps(99.98, 100.02)), 6)
    2.0
    """
    return spread_bps(bid, ask) / 2.0


def book_imbalance(bid_size, ask_size):
    """盘口不平衡度 I = Q_bid / (Q_bid + Q_ask)，取值在 [0, 1]。大于 0.5 表示买盘挂单更厚。

    >>> float(book_imbalance(10, 30))
    0.25
    """
    qb, qa = _arr(bid_size, "bid_size"), _arr(ask_size, "ask_size")
    if np.any(qb < 0) or np.any(qa < 0):
        raise ValueError("挂单量必须 >= 0")
    tot = qb + qa
    if np.any(tot == 0):
        raise ValueError("总挂单量必须 > 0")
    return qb / tot


def weighted_mid(bid, ask, bid_size, ask_size):
    """挂单量加权中间价：(P_bid*Q_ask + P_ask*Q_bid) / (Q_bid + Q_ask)。

    卖盘单薄会把公允价值拉向卖一价，买盘单薄则拉向买一价。

    >>> round(float(weighted_mid(99.98, 100.02, 10, 30)), 6)
    99.99
    """
    b, a = _arr(bid, "bid"), _arr(ask, "ask")
    qb, qa = _arr(bid_size, "bid_size"), _arr(ask_size, "ask_size")
    if np.any(qb < 0) or np.any(qa < 0):
        raise ValueError("挂单量必须 >= 0")
    tot = qb + qa
    if np.any(tot == 0):
        raise ValueError("总挂单量必须 > 0")
    if np.any(a < b):
        raise ValueError("卖一价 ask 必须 >= 买一价 bid")
    return (b * qa + a * qb) / tot


def sqrt_impact(sigma, order_size, daily_volume, y: float = 1.0):
    """平方根冲击模型：dP/P = Y * sigma * sqrt(Q / V)。

    sigma 为日波动率（0.02 表示 2%）。返回价格变动的相对比例。

    >>> round(float(sqrt_impact(0.02, 1, 100)), 6)
    0.002
    """
    s, q, v = _arr(sigma, "sigma"), _arr(order_size, "order_size"), _arr(daily_volume, "daily_volume")
    if np.any(s < 0):
        raise ValueError("sigma 必须 >= 0")
    if np.any(q < 0):
        raise ValueError("order_size 必须 >= 0")
    if np.any(v <= 0):
        raise ValueError("daily_volume 必须 > 0")
    if y < 0:
        raise ValueError("y 必须 >= 0")
    return y * s * np.sqrt(q / v)


def vwap(prices, quantities) -> float:
    """成交量加权平均价（VWAP）：sum(p*q) / sum(q)。

    >>> vwap([100, 101], [10, 30])
    100.75
    """
    p, q = _arr(prices, "prices"), _arr(quantities, "quantities")
    if p.shape != q.shape or p.ndim != 1 or p.size == 0:
        raise ValueError("prices 和 quantities 必须是等长且非空的一维数组")
    if np.any(q < 0) or q.sum() <= 0:
        raise ValueError("quantities 必须 >= 0 且总和为正")
    return float(np.dot(p, q) / q.sum())


def twap(prices) -> float:
    """时间加权平均价（TWAP）：按时间均匀切片，即普通算术均值。

    >>> twap([100, 101])
    100.5
    """
    p = _arr(prices, "prices")
    if p.ndim != 1 or p.size == 0:
        raise ValueError("prices 必须是非空一维数组")
    return float(p.mean())


def implementation_shortfall(side: str, decision_price: float, fill_prices, fill_quantities,
                             total_quantity: float | None = None, final_price: float | None = None) -> float:
    """执行落差（Implementation Shortfall）= 纸面盈亏 - 实际盈亏，以金额成本计（正值表示亏损）。

    side 取 "buy" 或 "sell"。纸面交易假设整笔订单按 decision_price 成交；
    实际交易按各笔成交价计算。未成交部分（当 total_quantity 大于已成交总量时）
    按 final_price 计入机会成本。

    >>> round(implementation_shortfall("buy", 100, [100.1, 100.3], [50, 50]), 6)
    20.0
    """
    if side not in ("buy", "sell"):
        raise ValueError("side 必须是 'buy' 或 'sell'")
    if decision_price <= 0:
        raise ValueError("decision_price 必须为正数")
    p, q = _arr(fill_prices, "fill_prices"), _arr(fill_quantities, "fill_quantities")
    if p.shape != q.shape or p.ndim != 1:
        raise ValueError("成交价格与成交数量必须是等长的一维数组")
    if np.any(q < 0):
        raise ValueError("成交数量必须 >= 0")
    sgn = 1.0 if side == "buy" else -1.0
    cost = sgn * float(np.dot(p - decision_price, q))
    filled = float(q.sum())
    if total_quantity is not None:
        if total_quantity < filled:
            raise ValueError("total_quantity 小于已成交数量")
        if total_quantity > filled:
            if final_price is None:
                raise ValueError("存在未成交数量时必须提供 final_price")
            cost += sgn * (final_price - decision_price) * (total_quantity - filled)
    return float(cost)


def reservation_price(mid, inventory, gamma, sigma, time_left):
    """Avellaneda-Stoikov 保留价格：r = s - q * gamma * sigma^2 * (T - t)。

    持有净多头库存（q > 0）会将 r 压低到中间价下方，从而更容易卖出降库存。

    >>> round(float(reservation_price(100, 5, 0.1, 2, 1)), 6)
    98.0
    """
    s, q, g, sg, tl = (_arr(x, n) for x, n in
                       ((mid, "mid"), (inventory, "inventory"), (gamma, "gamma"),
                        (sigma, "sigma"), (time_left, "time_left")))
    if np.any(g <= 0):
        raise ValueError("gamma 必须 > 0")
    if np.any(sg < 0):
        raise ValueError("sigma 必须 >= 0")
    if np.any(tl < 0):
        raise ValueError("time_left 必须 >= 0")
    return s - q * g * sg**2 * tl


def optimal_spread(gamma, sigma, time_left, k):
    """Avellaneda-Stoikov 最优总价差：gamma * sigma^2 * (T - t) + (2/gamma) * ln(1 + gamma/k)。

    >>> round(float(optimal_spread(0.1, 0.02, 1, 1.5)), 4)
    1.2908
    """
    g, sg, tl, kk = (_arr(x, n) for x, n in
                     ((gamma, "gamma"), (sigma, "sigma"), (time_left, "time_left"), (k, "k")))
    if np.any(g <= 0):
        raise ValueError("gamma 必须 > 0")
    if np.any(sg < 0):
        raise ValueError("sigma 必须 >= 0")
    if np.any(tl < 0):
        raise ValueError("time_left 必须 >= 0")
    if np.any(kk <= 0):
        raise ValueError("k 必须 > 0")
    return g * sg**2 * tl + (2.0 / g) * np.log1p(g / kk)


def as_quotes(mid, inventory, gamma, sigma, time_left, k):
    """以保留价格为中心的双边报价：(r - spread/2, r + spread/2)。

    >>> b, a = as_quotes(100, 0, 0.1, 0.02, 1, 1.5)
    >>> round(float(a - b), 4)
    1.2908
    """
    r = reservation_price(mid, inventory, gamma, sigma, time_left)
    half = optimal_spread(gamma, sigma, time_left, k) / 2.0
    return r - half, r + half
