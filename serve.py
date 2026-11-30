#!/usr/bin/env python3
# 📡 Signals → https://194-242-56-10.sslip.io/m/gh
"""本地中文交互式量化数学速查表与试算服务。

运行方式：
    .venv/bin/python serve.py
    # 或指定端口：
    .venv/bin/python serve.py --port 8080
"""
from __future__ import annotations

import argparse
import glob
import json
import mimetypes
import os
import re
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

import qtmath as qm

ROOT = Path(__file__).resolve().parent
WEB_DIR = ROOT / "web"

ROLES = [
    {
        "id": "researcher",
        "name": "量化研究员",
        "en": "Quant Researcher",
        "desc": "挖掘交易信号并构建预测模型。最侧重第 1、2、5、10 关。",
        "levels": [1, 2, 5, 10],
    },
    {
        "id": "developer",
        "name": "量化开发工程师",
        "en": "Quant Developer",
        "desc": "将数学模型转化为高速、稳健的生产系统。重点第 1–3、9 关及软件工程。",
        "levels": [1, 2, 3, 9],
    },
    {
        "id": "trader",
        "name": "量化交易员",
        "en": "Quant Trader",
        "desc": "在不确定性中快速定价、管理仓位与执行。重点第 1、7、8、9 关。",
        "levels": [1, 7, 8, 9],
    },
    {
        "id": "risk",
        "name": "风险量化分析师",
        "en": "Risk Quant",
        "desc": "度量极端尾部亏损、组合联动与回撤风险。重点第 2、3、5、8 关。",
        "levels": [2, 3, 5, 8],
    },
]

PATHS = [
    {"id": "beginner", "name": "初学者", "summary": "第 1 → 2 → 3 → 4 关，然后亲手搭建第一个回测系统。", "levels": [1, 2, 3, 4]},
    {"id": "systematic", "name": "系统化交易员", "summary": "在基础之上补充第 5 → 8 → 9 → 10 关。", "levels": [5, 8, 9, 10]},
    {"id": "options", "name": "期权交易员", "summary": "补充第 6 → 7 关，随后学习第 8 关。", "levels": [6, 7, 8]},
    {"id": "all", "name": "全栈量化研究员", "summary": "全部十关，第 10 关决定前面的一切是否真实有效。", "levels": [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]},
]

RESOURCES = [
    {"name": "MIT OCW 18.S096", "desc": "金融数学应用（Math with Applications in Finance）", "url": "https://ocw.mit.edu/courses/18-s096-topics-in-mathematics-with-applications-in-finance-fall-2013/"},
    {"name": "3Blue1Brown", "desc": "线性代数与微积分的本质（直观几何理解）", "url": "https://www.3blue1brown.com/"},
    {"name": "Khan Academy", "desc": "概率论与统计学基础课程", "url": "https://www.khanacademy.org/math/statistics-probability"},
    {"name": "Kenneth French Data Library", "desc": "免费公开的经典金融因子历史数据库", "url": "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html"},
    {"name": "StatQuest", "desc": "可视化讲解统计学与机器学习核心直觉", "url": "https://statquest.org/"},
]

# 覆盖全部 10 个关卡的 30 个实时 Python (qtmath) 计算器配置
CALCULATORS: dict[str, dict[str, Any]] = {
    "1.1": {
        "title": "贝叶斯后验概率计算",
        "fn_label": "qtmath.probability.bayes_posterior",
        "fields": [
            {"name": "prior", "label": "先验概率 P(A)", "default": 0.10, "step": 0.01, "min": 0, "max": 1},
            {"name": "p_pos_given_a", "label": "真阳性率 P(+|A)", "default": 0.80, "step": 0.01, "min": 0, "max": 1},
            {"name": "p_pos_given_not_a", "label": "假阳性率 P(+|¬A)", "default": 0.20, "step": 0.01, "min": 0, "max": 1},
        ],
    },
    "1.3": {
        "title": "两随机变量之和的方差",
        "fn_label": "qtmath.probability.variance_of_sum",
        "fields": [
            {"name": "var_x", "label": "Var(X)", "default": 0.04, "step": 0.005, "min": 0},
            {"name": "var_y", "label": "Var(Y)", "default": 0.04, "step": 0.005, "min": 0},
            {"name": "cov_xy", "label": "Cov(X, Y)", "default": 0.02, "step": 0.005},
        ],
    },
    "1.5": {
        "title": "泊松分布（订单到达概率）",
        "fn_label": "qtmath.probability.poisson_pmf / poisson_cdf",
        "fields": [
            {"name": "lam", "label": "平均到达率 λ", "default": 5, "step": 0.5, "min": 0.01},
            {"name": "k", "label": "到达次数 k", "default": 3, "step": 1, "min": 0, "integer": True},
        ],
    },
    "2.1": {
        "title": "样本均值标准误",
        "fn_label": "qtmath.statistics.standard_error",
        "fields": [
            {"name": "sigma", "label": "单次标准差 σ", "default": 100, "step": 5, "min": 0},
            {"name": "n", "label": "样本数量 n", "default": 100, "step": 10, "min": 1, "integer": True},
        ],
    },
    "2.2": {
        "title": "夏普比率 t 统计量与 p 值",
        "fn_label": "qtmath.statistics.sharpe_t_stat / sharpe_p_value",
        "fields": [
            {"name": "sharpe", "label": "周期夏普比率 SR", "default": 0.2, "step": 0.05},
            {"name": "periods", "label": "周期数量 T（与 SR 同单位）", "default": 36, "step": 1, "min": 1},
        ],
    },
    "2.5": {
        "title": "多重检验伪胜出概率",
        "fn_label": "qtmath.statistics.prob_at_least_one_false_win",
        "fields": [
            {"name": "n_tests", "label": "回测/检验次数 N", "default": 20, "step": 1, "min": 1, "integer": True},
            {"name": "alpha", "label": "单次显著性水平 α", "default": 0.05, "step": 0.01, "min": 0.0001, "max": 0.99},
        ],
    },
    "3.2": {
        "title": "两资产组合波动率",
        "fn_label": "qtmath.linear_algebra.two_asset_volatility",
        "fields": [
            {"name": "w1", "label": "资产 1 权重 w₁", "default": 0.5, "step": 0.05, "min": 0, "max": 1},
            {"name": "vol1", "label": "资产 1 波动率 σ₁", "default": 0.20, "step": 0.01, "min": 0},
            {"name": "vol2", "label": "资产 2 波动率 σ₂", "default": 0.20, "step": 0.01, "min": 0},
            {"name": "rho", "label": "相关系数 ρ", "default": 0.50, "step": 0.05, "min": -1, "max": 1},
        ],
    },
    "4.1": {
        "title": "期权盈亏泰勒二阶近似",
        "fn_label": "qtmath.optimization.option_pnl_taylor",
        "fields": [
            {"name": "delta", "label": "Delta (Δ)", "default": 0.64, "step": 0.05},
            {"name": "gamma", "label": "Gamma (Γ)", "default": 0.019, "step": 0.005},
            {"name": "theta", "label": "年化 Theta (Θ)", "default": -6.4, "step": 0.5},
            {"name": "d_s", "label": "标的价格变动 dS", "default": 2.0, "step": 0.5},
            {"name": "dt", "label": "时间流逝 dt（年）", "default": 0.004, "step": 0.002, "min": 0},
        ],
    },
    "4.3": {
        "title": "约束乘积最大化（x + y = S）",
        "fn_label": "qtmath.optimization.lagrange_max_product",
        "fields": [
            {"name": "total", "label": "约束总和 S = x + y", "default": 10, "step": 1, "min": 0.01},
        ],
    },
    "4.5": {
        "title": "波动率拖累与几何增长率",
        "fn_label": "qtmath.optimization.volatility_drag_growth",
        "fields": [
            {"name": "mean", "label": "算术平均年化收益 μ", "default": 0.10, "step": 0.01},
            {"name": "sigma", "label": "年化波动率 σ", "default": 0.20, "step": 0.01, "min": 0},
        ],
    },
    "5.1": {
        "title": "日波动率年化换算",
        "fn_label": "qtmath.time_series.annualize_vol",
        "fields": [
            {"name": "sigma_daily", "label": "日波动率 σ_day", "default": 0.01, "step": 0.002, "min": 0},
            {"name": "periods", "label": "每年交易日数", "default": 252, "step": 1, "min": 1, "integer": True},
        ],
    },
    "5.4": {
        "title": "均值回归半衰期",
        "fn_label": "qtmath.time_series.half_life",
        "fields": [
            {"name": "lam", "label": "回归速度 λ（须为负数）", "default": -0.05, "step": 0.01, "max": -0.0001},
        ],
    },
    "5.5": {
        "title": "GARCH(1,1) 长期波动率与下期预测",
        "fn_label": "qtmath.time_series.garch_next_variance / garch_long_run_variance",
        "fields": [
            {"name": "omega", "label": "常数项 ω", "default": 0.00001, "step": 0.000005, "min": 0.0000001},
            {"name": "alpha", "label": "冲击系数 α", "default": 0.08, "step": 0.01, "min": 0, "max": 0.99},
            {"name": "beta", "label": "持续系数 β", "default": 0.90, "step": 0.01, "min": 0, "max": 0.99},
            {"name": "prev_return", "label": "昨日收益率 εₜ₋₁", "default": -0.03, "step": 0.005},
            {"name": "prev_vol", "label": "昨日日波动率 σₜ₋₁", "default": 0.015, "step": 0.002, "min": 0.0001},
        ],
    },
    "6.1": {
        "title": "随机游走典型偏离距离",
        "fn_label": "qtmath.stochastic.random_walk_typical_distance",
        "fields": [
            {"name": "t", "label": "步数 t", "default": 100, "step": 10, "min": 0},
            {"name": "sigma", "label": "单步标准差 σ", "default": 1.0, "step": 0.1, "min": 0},
        ],
    },
    "6.3": {
        "title": "几何布朗运动（GBM）期望价与对数漂移",
        "fn_label": "qtmath.stochastic.gbm_expected_price / gbm_log_drift",
        "fields": [
            {"name": "s0", "label": "初始价格 S₀", "default": 100, "step": 5, "min": 0.01},
            {"name": "mu", "label": "年化漂移率 μ", "default": 0.08, "step": 0.01},
            {"name": "sigma", "label": "年化波动率 σ", "default": 0.20, "step": 0.01, "min": 0},
            {"name": "t", "label": "时间 T（年）", "default": 1.0, "step": 0.25, "min": 0},
        ],
    },
    "6.5": {
        "title": "赌徒破产胜率（公平 / 非公平）",
        "fn_label": "qtmath.stochastic.gamblers_ruin_win_probability / gamblers_ruin_unfair",
        "fields": [
            {"name": "start", "label": "初始本金 i", "default": 30, "step": 5, "min": 1, "integer": True},
            {"name": "target", "label": "目标资金 N", "default": 100, "step": 10, "min": 2, "integer": True},
            {"name": "p", "label": "单局胜率 p（0.5 为公平博弈）", "default": 0.50, "step": 0.01, "min": 0.01, "max": 0.99},
        ],
    },
    "7.1": {
        "title": "Black-Scholes 欧式期权定价",
        "fn_label": "qtmath.derivatives.black_scholes_call / black_scholes_put",
        "fields": [
            {"name": "S", "label": "标的现价 S", "default": 100, "step": 1, "min": 0.01},
            {"name": "K", "label": "行权价 K", "default": 100, "step": 1, "min": 0.01},
            {"name": "r", "label": "无风险利率 r", "default": 0.05, "step": 0.005},
            {"name": "sigma", "label": "年化波动率 σ", "default": 0.20, "step": 0.01, "min": 0.001},
            {"name": "T", "label": "剩余期限 T（年）", "default": 1.0, "step": 0.1, "min": 0.001},
        ],
    },
    "7.2": {
        "title": "看涨-看跌平价反推看跌期权价",
        "fn_label": "qtmath.derivatives.put_from_call",
        "fields": [
            {"name": "call", "label": "看涨期权价格 C", "default": 10.45, "step": 0.1, "min": 0},
            {"name": "S", "label": "标的现价 S", "default": 100, "step": 1, "min": 0.01},
            {"name": "K", "label": "行权价 K", "default": 100, "step": 1, "min": 0.01},
            {"name": "r", "label": "无风险利率 r", "default": 0.05, "step": 0.005},
            {"name": "T", "label": "剩余期限 T（年）", "default": 1.0, "step": 0.1, "min": 0.001},
        ],
    },
    "7.3": {
        "title": "希腊字母（Greeks）全量计算",
        "fn_label": "qtmath.derivatives.delta / gamma / vega / theta / rho",
        "fields": [
            {"name": "S", "label": "标的现价 S", "default": 100, "step": 1, "min": 0.01},
            {"name": "K", "label": "行权价 K", "default": 100, "step": 1, "min": 0.01},
            {"name": "r", "label": "无风险利率 r", "default": 0.05, "step": 0.005},
            {"name": "sigma", "label": "年化波动率 σ", "default": 0.20, "step": 0.01, "min": 0.001},
            {"name": "T", "label": "剩余期限 T（年）", "default": 1.0, "step": 0.1, "min": 0.001},
        ],
    },
    "7.4": {
        "title": "由市场价格反推隐含波动率（IV）",
        "fn_label": "qtmath.derivatives.implied_vol",
        "fields": [
            {"name": "price", "label": "看涨期权市场价格", "default": 10.45, "step": 0.25, "min": 0.01},
            {"name": "S", "label": "标的现价 S", "default": 100, "step": 1, "min": 0.01},
            {"name": "K", "label": "行权价 K", "default": 100, "step": 1, "min": 0.01},
            {"name": "r", "label": "无风险利率 r", "default": 0.05, "step": 0.005},
            {"name": "T", "label": "剩余期限 T（年）", "default": 1.0, "step": 0.1, "min": 0.001},
        ],
    },
    "7.5": {
        "title": "Delta 对冲期权 Gamma 盈亏",
        "fn_label": "qtmath.derivatives.gamma_pnl / breakeven_move",
        "fields": [
            {"name": "gamma_", "label": "期权 Gamma (Γ)", "default": 0.019, "step": 0.002, "min": 0},
            {"name": "S", "label": "标的现价 S", "default": 100, "step": 1, "min": 0.01},
            {"name": "realized_vol", "label": "已实现年化波动率", "default": 0.25, "step": 0.01, "min": 0},
            {"name": "implied_vol_", "label": "隐含年化波动率", "default": 0.20, "step": 0.01, "min": 0},
            {"name": "dt", "label": "持有时间 dt（1/252 ≈ 0.00397）", "default": 0.00397, "step": 0.001, "min": 0.0001},
        ],
    },
    "8.1": {
        "title": "CAPM 预期收益率",
        "fn_label": "qtmath.risk.capm_expected_return",
        "fields": [
            {"name": "beta_i", "label": "资产 Beta (β)", "default": 1.2, "step": 0.1},
            {"name": "rf", "label": "无风险利率 r_f", "default": 0.04, "step": 0.005},
            {"name": "market_return", "label": "市场预期收益 E[R_m]", "default": 0.10, "step": 0.01},
        ],
    },
    "8.3": {
        "title": "夏普比率年化换算",
        "fn_label": "qtmath.risk.annualize_sharpe",
        "fields": [
            {"name": "sr_period", "label": "单周期夏普比率", "default": 0.10, "step": 0.02},
            {"name": "periods_per_year", "label": "每年周期数（日频 252 / 月频 12）", "default": 252, "step": 1, "min": 1},
        ],
    },
    "8.4": {
        "title": "凯利公式最优仓位（满凯利 / 半凯利）",
        "fn_label": "qtmath.risk.kelly_bet_fraction",
        "fields": [
            {"name": "p", "label": "胜率 p", "default": 0.55, "step": 0.01, "min": 0.001, "max": 0.999},
            {"name": "b", "label": "盈亏比（赔率）b", "default": 1.0, "step": 0.1, "min": 0.01},
        ],
    },
    "8.5": {
        "title": "正态参数法 VaR 与预期亏空 ES",
        "fn_label": "qtmath.risk.parametric_var / parametric_es",
        "fields": [
            {"name": "value", "label": "组合净值 V（美元）", "default": 1000000, "step": 100000, "min": 1},
            {"name": "sigma", "label": "日波动率 σ", "default": 0.02, "step": 0.005, "min": 0.0001},
            {"name": "confidence", "label": "置信水平（如 0.95 / 0.99）", "default": 0.95, "step": 0.01, "min": 0.51, "max": 0.999},
        ],
    },
    "9.1": {
        "title": "买卖价差（bps）与中间价",
        "fn_label": "qtmath.microstructure.mid_price / spread_bps",
        "fields": [
            {"name": "bid", "label": "买一价 Bid", "default": 99.98, "step": 0.01, "min": 0.01},
            {"name": "ask", "label": "卖一价 Ask", "default": 100.02, "step": 0.01, "min": 0.01},
        ],
    },
    "9.2": {
        "title": "订单簿失衡度与加权中间价",
        "fn_label": "qtmath.microstructure.book_imbalance / weighted_mid",
        "fields": [
            {"name": "bid", "label": "买一价 P_bid", "default": 99.98, "step": 0.01, "min": 0.01},
            {"name": "ask", "label": "卖一价 P_ask", "default": 100.02, "step": 0.01, "min": 0.01},
            {"name": "bid_size", "label": "买一挂单量 Q_bid", "default": 10, "step": 5, "min": 0},
            {"name": "ask_size", "label": "卖一挂单量 Q_ask", "default": 30, "step": 5, "min": 0},
        ],
    },
    "9.3": {
        "title": "平方根市场冲击成本估算",
        "fn_label": "qtmath.microstructure.sqrt_impact",
        "fields": [
            {"name": "sigma", "label": "日波动率 σ", "default": 0.02, "step": 0.005, "min": 0},
            {"name": "order_size", "label": "下单数量 Q", "default": 10000, "step": 1000, "min": 0},
            {"name": "daily_volume", "label": "日成交量 V", "default": 1000000, "step": 100000, "min": 1},
            {"name": "y", "label": "市场常数 Y", "default": 1.0, "step": 0.1, "min": 0.01},
        ],
    },
    "9.5": {
        "title": "Avellaneda-Stoikov 做市保留价与最优报价",
        "fn_label": "qtmath.microstructure.as_quotes",
        "fields": [
            {"name": "mid", "label": "当前中间价 s", "default": 100.0, "step": 0.5, "min": 0.01},
            {"name": "inventory", "label": "当前库存 q（正为净多头）", "default": 5, "step": 1},
            {"name": "gamma", "label": "风险厌恶系数 γ", "default": 0.1, "step": 0.05, "min": 0.001},
            {"name": "sigma", "label": "绝对价格波动率 σ", "default": 2.0, "step": 0.2, "min": 0.01},
            {"name": "time_left", "label": "剩余时间 T - t", "default": 0.5, "step": 0.1, "min": 0.001},
            {"name": "k", "label": "订单流衰减参数 k", "default": 1.5, "step": 0.2, "min": 0.01},
        ],
    },
    "10.3": {
        "title": "紧缩夏普比率：N 次随机尝试的期望最大夏普",
        "fn_label": "qtmath.research.expected_max_sharpe",
        "fields": [
            {"name": "n_trials", "label": "尝试策略总数 N", "default": 50, "step": 10, "min": 2, "integer": True},
            {"name": "sr_std", "label": "策略夏普标准差 σ(SR)", "default": 0.5, "step": 0.05, "min": 0.01},
        ],
    },
    "10.4": {
        "title": "分类器精确率、召回率与 F1",
        "fn_label": "qtmath.research.precision / recall / f1_score",
        "fields": [
            {"name": "tp", "label": "真阳性 TP", "default": 40, "step": 5, "min": 0, "integer": True},
            {"name": "fp", "label": "假阳性 FP", "default": 10, "step": 5, "min": 0, "integer": True},
            {"name": "fn", "label": "假阴性 FN", "default": 20, "step": 5, "min": 0, "integer": True},
        ],
    },
}


def _parse_level_markdowns() -> tuple[dict[int, dict[str, Any]], dict[str, dict[str, Any]]]:
    """解析 10 个关卡的中文 README，提取完整算例、面试答案与代码示例。"""
    level_meta: dict[int, dict[str, Any]] = {}
    formula_details: dict[str, dict[str, Any]] = {}

    for md_path in sorted(glob.glob(str(ROOT / "levels" / "*" / "README.md"))):
        rel = os.path.relpath(md_path, ROOT)
        m_num = re.search(r"levels/(\d+)-", rel)
        if not m_num:
            continue
        lvl_num = int(m_num.group(1))
        text = Path(md_path).read_text(encoding="utf-8")

        who_match = re.search(r"\*\*适用人群：\*\*\s*(.+)", text)
        who_needs = who_match.group(1).strip() if who_match else ""
        code_file_match = re.search(r"`(qtmath/level\d+_[^`]+\.py)`", text)
        code_file = code_file_match.group(1) if code_file_match else f"qtmath/level{lvl_num:02d}.py"
        level_meta[lvl_num] = {
            "who_needs": who_needs,
            "code_file": code_file,
            "doc_path": rel,
        }

        sections = re.split(r"(?m)^###\s+(?=\d+\.\d+\s)", text)
        for sec in sections[1:]:
            header_m = re.match(r"(\d+\.\d+)\s+(.+)", sec)
            if not header_m:
                continue
            fid = header_m.group(1).strip()
            body = sec[header_m.end():].strip()
            # 截断尾部导航分隔线（如第 5 个公式后的底部翻页栏）
            body = re.split(r"\n---\s*\n(?:\[|←)", body, maxsplit=1)[0].strip()

            latex_m = re.search(r"\$\$([\s\S]*?)\$\$", body)
            latex = latex_m.group(1).strip() if latex_m else ""

            means_m = re.search(r"\*\*含义。\*\*\s*([\s\S]*?)(?=\n\*\*实战如何赚钱。\*\*)", body)
            means_full = means_m.group(1).strip() if means_m else ""

            pays_m = re.search(r"\*\*实战如何赚钱。\*\*\s*([\s\S]*?)(?=\n\*\*面试考法。\*\*)", body)
            pays_full = pays_m.group(1).strip() if pays_m else ""

            interview_m = re.search(r"\*\*面试考法。\*\*\s*([\s\S]*?)(?=\n<details>)", body)
            interview_q = interview_m.group(1).strip() if interview_m else ""

            answer_m = re.search(r"<details><summary>[^<]*</summary>\s*([\s\S]*?)\s*</details>", body)
            interview_a = answer_m.group(1).strip() if answer_m else ""

            code_m = re.search(r"```python\s*\n([\s\S]*?)\n```", body)
            code_snippet = code_m.group(1).strip() if code_m else ""

            formula_details[fid] = {
                "latex": latex,
                "means_full": means_full,
                "pays_full": pays_full,
                "interview_q": interview_q,
                "interview_a": interview_a,
                "code": code_snippet,
            }

    return level_meta, formula_details


def build_content_payload() -> dict[str, Any]:
    formulas_raw = json.loads((ROOT / "data" / "formulas.json").read_text(encoding="utf-8"))
    tutor_prompt = (ROOT / "data" / "tutor-prompt.txt").read_text(encoding="utf-8")
    level_meta, details_map = _parse_level_markdowns()

    levels_by_num: dict[int, dict[str, Any]] = {}
    for row in formulas_raw:
        lvl = int(row["level"])
        if lvl not in levels_by_num:
            meta = level_meta.get(lvl, {})
            levels_by_num[lvl] = {
                "level": lvl,
                "name": row["level_name"],
                "tagline": row["level_tagline"],
                "tools": row["tools"],
                "who_needs": meta.get("who_needs", ""),
                "code_file": meta.get("code_file", ""),
                "doc_path": meta.get("doc_path", ""),
                "formulas": [],
            }
        fid = row["id"]
        det = details_map.get(fid, {})
        levels_by_num[lvl]["formulas"].append(
            {
                "id": fid,
                "level": lvl,
                "name": row["formula_name"],
                "formula": row["formula"],
                "means": row["means"],
                "pays": row["pays"],
                "interview": row["interview"],
                "latex": det.get("latex", ""),
                "means_full": det.get("means_full") or row["means"],
                "pays_full": det.get("pays_full") or row["pays"],
                "interview_q": det.get("interview_q") or row["interview"],
                "interview_a": det.get("interview_a", ""),
                "code": det.get("code", ""),
                "calculator": CALCULATORS.get(fid),
            }
        )

    levels = [levels_by_num[k] for k in sorted(levels_by_num)]
    return {
        "levels": levels,
        "roles": ROLES,
        "paths": PATHS,
        "resources": RESOURCES,
        "tutor_prompt": tutor_prompt,
        "stats": {
            "levels": len(levels),
            "formulas": len(formulas_raw),
            "calculators": len(CALCULATORS),
        },
    }


def run_calculator(fid: str, params: dict[str, Any]) -> dict[str, Any]:
    """调用本地真实 qtmath 函数执行计算。"""
    def f(key: str) -> float:
        return float(params[key])

    def i(key: str) -> int:
        return int(round(float(params[key])))

    if fid == "1.1":
        val = qm.probability.bayes_posterior(f("prior"), f("p_pos_given_a"), f("p_pos_given_not_a"))
        return {
            "results": [
                {"label": "后验概率 P(A | +)", "value": f"{val:.4f} ({val * 100:.2f}%)", "highlight": True},
            ],
            "call": f"qm.probability.bayes_posterior({f('prior')}, {f('p_pos_given_a')}, {f('p_pos_given_not_a')})",
        }
    if fid == "1.3":
        v = qm.probability.variance_of_sum(f("var_x"), f("var_y"), f("cov_xy"))
        return {
            "results": [
                {"label": "总方差 Var(X + Y)", "value": f"{v:.6f}", "highlight": True},
                {"label": "总标准差 Std(X + Y)", "value": f"{v ** 0.5:.4f} ({v ** 0.5 * 100:.2f}%)"},
            ],
            "call": f"qm.probability.variance_of_sum({f('var_x')}, {f('var_y')}, {f('cov_xy')})",
        }
    if fid == "1.5":
        pmf = float(qm.probability.poisson_pmf(i("k"), f("lam")))
        cdf = float(qm.probability.poisson_cdf(i("k"), f("lam")))
        return {
            "results": [
                {"label": f"恰好到达 {i('k')} 次概率 P(X = k)", "value": f"{pmf:.4f} ({pmf * 100:.2f}%)", "highlight": True},
                {"label": f"最多到达 {i('k')} 次概率 P(X ≤ k)", "value": f"{cdf:.4f} ({cdf * 100:.2f}%)"},
            ],
            "call": f"qm.probability.poisson_pmf({i('k')}, {f('lam')})",
        }
    if fid == "2.1":
        se = float(qm.statistics.standard_error(f("sigma"), i("n")))
        return {
            "results": [
                {"label": "均值标准误 SE", "value": f"{se:.4f}", "highlight": True},
                {"label": "95% 置信区间半宽 (±1.96 SE)", "value": f"±{1.96 * se:.4f}"},
            ],
            "call": f"qm.statistics.standard_error({f('sigma')}, {i('n')})",
        }
    if fid == "2.2":
        t = float(qm.statistics.sharpe_t_stat(f("sharpe"), f("periods")))
        pv = float(qm.statistics.sharpe_p_value(f("sharpe"), f("periods")))
        sig = "在 5% 水平显著" if pv < 0.05 else "尚未达到 5% 统计显著"
        return {
            "results": [
                {"label": "t 统计量", "value": f"{t:.3f}", "highlight": True},
                {"label": "双侧 p 值", "value": f"{pv:.4f}（{sig}）"},
            ],
            "call": f"qm.statistics.sharpe_t_stat({f('sharpe')}, {f('periods')})",
        }
    if fid == "2.5":
        p_false = float(qm.statistics.prob_at_least_one_false_win(i("n_tests"), f("alpha")))
        bonf = float(qm.statistics.bonferroni_alpha(f("alpha"), i("n_tests")))
        return {
            "results": [
                {"label": "至少出现 1 个伪胜者的概率", "value": f"{p_false * 100:.2f}%", "highlight": True},
                {"label": "Bonferroni 校正后阈值 α'", "value": f"{bonf:.5f} ({bonf * 100:.3f}%)"},
            ],
            "call": f"qm.statistics.prob_at_least_one_false_win({i('n_tests')}, {f('alpha')})",
        }
    if fid == "3.2":
        vol = float(qm.linear_algebra.two_asset_volatility(f("w1"), f("vol1"), f("vol2"), f("rho")))
        return {
            "results": [
                {"label": "投资组合波动率 σ_p", "value": f"{vol * 100:.2f}%", "highlight": True},
                {"label": "组合方差 σ_p²", "value": f"{vol * vol:.6f}"},
            ],
            "call": f"qm.linear_algebra.two_asset_volatility({f('w1')}, {f('vol1')}, {f('vol2')}, {f('rho')})",
        }
    if fid == "4.1":
        pnl = float(qm.optimization.option_pnl_taylor(f("delta"), f("gamma"), f("theta"), f("d_s"), f("dt")))
        return {
            "results": [
                {"label": "期权近似盈亏 ΔV", "value": f"{pnl:+.4f}", "highlight": True},
                {"label": "其中 Delta 项 / Gamma 项 / Theta 项", "value": f"{f('delta') * f('d_s'):+.3f} / {0.5 * f('gamma') * f('d_s') ** 2:+.3f} / {f('theta') * f('dt'):+.3f}"},
            ],
            "call": f"qm.optimization.option_pnl_taylor({f('delta')}, {f('gamma')}, {f('theta')}, {f('d_s')}, {f('dt')})",
        }
    if fid == "4.3":
        x, y, prod = qm.optimization.lagrange_max_product(f("total"))
        return {
            "results": [
                {"label": "最大乘积 x·y", "value": f"{prod:.4f}", "highlight": True},
                {"label": "最优解 (x*, y*)", "value": f"({x:.4f}, {y:.4f})"},
            ],
            "call": f"qm.optimization.lagrange_max_product({f('total')})",
        }
    if fid == "4.5":
        g = float(qm.optimization.volatility_drag_growth(f("mean"), f("sigma")))
        drag = 0.5 * f("sigma") ** 2
        return {
            "results": [
                {"label": "预期复合增长率 g ≈ μ - σ²/2", "value": f"{g * 100:.2f}%", "highlight": True},
                {"label": "波动率拖累 σ²/2", "value": f"-{drag * 100:.2f}%"},
            ],
            "call": f"qm.optimization.volatility_drag_growth({f('mean')}, {f('sigma')})",
        }
    if fid == "5.1":
        ann = float(qm.time_series.annualize_vol(f("sigma_daily"), i("periods")))
        return {
            "results": [
                {"label": "年化波动率 σ_yr", "value": f"{ann * 100:.2f}%", "highlight": True},
            ],
            "call": f"qm.time_series.annualize_vol({f('sigma_daily')}, {i('periods')})",
        }
    if fid == "5.4":
        hl = float(qm.time_series.half_life(f("lam")))
        return {
            "results": [
                {"label": "均值回归半衰期（期数/天）", "value": f"{hl:.2f}", "highlight": True},
            ],
            "call": f"qm.time_series.half_life({f('lam')})",
        }
    if fid == "5.5":
        omega, alpha, beta = f("omega"), f("alpha"), f("beta")
        lr_var = float(qm.time_series.garch_long_run_variance(omega, alpha, beta))
        next_var = float(qm.time_series.garch_next_variance(omega, alpha, beta, f("prev_return"), f("prev_vol") ** 2))
        return {
            "results": [
                {"label": "下一日预测波动率 σ_t", "value": f"{next_var ** 0.5 * 100:.2f}%（年化 {(next_var * 252) ** 0.5 * 100:.2f}%）", "highlight": True},
                {"label": "长期均衡日波动率", "value": f"{lr_var ** 0.5 * 100:.2f}%（持久度 α+β = {alpha + beta:.3f}）"},
            ],
            "call": f"qm.time_series.garch_next_variance({omega}, {alpha}, {beta}, {f('prev_return')}, {f('prev_vol')**2:.6g})",
        }
    if fid == "6.1":
        dist = float(qm.stochastic.random_walk_typical_distance(f("t"), f("sigma")))
        var = float(qm.stochastic.random_walk_variance(f("t"), f("sigma")))
        return {
            "results": [
                {"label": "典型偏离距离 σ√t", "value": f"{dist:.4f}", "highlight": True},
                {"label": "累计方差 t·σ²", "value": f"{var:.4f}"},
            ],
            "call": f"qm.stochastic.random_walk_typical_distance({f('t')}, {f('sigma')})",
        }
    if fid == "6.3":
        exp_p = float(qm.stochastic.gbm_expected_price(f("s0"), f("mu"), f("t")))
        log_d = float(qm.stochastic.gbm_log_drift(f("mu"), f("sigma")))
        med_p = f("s0") * (2.718281828459045 ** (log_d * f("t")))
        return {
            "results": [
                {"label": "期末期望价格 E[S_T]", "value": f"{exp_p:.2f}", "highlight": True},
                {"label": "期末中位数价格 / 对数漂移", "value": f"{med_p:.2f}（μ - σ²/2 = {log_d * 100:.2f}%）"},
            ],
            "call": f"qm.stochastic.gbm_expected_price({f('s0')}, {f('mu')}, {f('t')})",
        }
    if fid == "6.5":
        st, tg, p = i("start"), i("target"), f("p")
        if abs(p - 0.5) < 1e-9:
            win = float(qm.stochastic.gamblers_ruin_win_probability(st, tg))
            call_str = f"qm.stochastic.gamblers_ruin_win_probability({st}, {tg})"
        else:
            win = float(qm.stochastic.gamblers_ruin_unfair(st, tg, p))
            call_str = f"qm.stochastic.gamblers_ruin_unfair({st}, {tg}, {p})"
        return {
            "results": [
                {"label": f"达到目标 {tg} 的胜率", "value": f"{win * 100:.2f}%", "highlight": True},
                {"label": "破产归零概率", "value": f"{(1 - win) * 100:.2f}%"},
            ],
            "call": call_str,
        }
    if fid == "7.1":
        S, K, r, sigma, T = f("S"), f("K"), f("r"), f("sigma"), f("T")
        c = float(qm.derivatives.black_scholes_call(S, K, r, sigma, T))
        p = float(qm.derivatives.black_scholes_put(S, K, r, sigma, T))
        return {
            "results": [
                {"label": "看涨期权理论价 Call", "value": f"{c:.4f}", "highlight": True},
                {"label": "看跌期权理论价 Put", "value": f"{p:.4f}"},
            ],
            "call": f"qm.derivatives.black_scholes_call({S}, {K}, {r}, {sigma}, {T})",
        }
    if fid == "7.2":
        p = float(qm.derivatives.put_from_call(f("call"), f("S"), f("K"), f("r"), f("T")))
        return {
            "results": [
                {"label": "平价推算看跌期权价 Put", "value": f"{p:.4f}", "highlight": True},
            ],
            "call": f"qm.derivatives.put_from_call({f('call')}, {f('S')}, {f('K')}, {f('r')}, {f('T')})",
        }
    if fid == "7.3":
        S, K, r, sigma, T = f("S"), f("K"), f("r"), f("sigma"), f("T")
        d = float(qm.derivatives.delta(S, K, r, sigma, T, "call"))
        g = float(qm.derivatives.gamma(S, K, r, sigma, T))
        v = float(qm.derivatives.vega(S, K, r, sigma, T))
        th = float(qm.derivatives.theta(S, K, r, sigma, T, "call"))
        rh = float(qm.derivatives.rho(S, K, r, sigma, T, "call"))
        return {
            "results": [
                {"label": "Delta (Call) / Gamma", "value": f"Δ = {d:.4f}   ·   Γ = {g:.5f}", "highlight": True},
                {"label": "Vega / Theta(年) / Rho", "value": f"ν = {v:.2f}   ·   Θ = {th:.2f}   ·   ρ = {rh:.2f}"},
            ],
            "call": f"qm.derivatives.delta({S}, {K}, {r}, {sigma}, {T}, 'call')",
        }
    if fid == "7.4":
        iv = float(qm.derivatives.implied_vol(f("price"), f("S"), f("K"), f("r"), f("T"), "call"))
        return {
            "results": [
                {"label": "隐含年化波动率 IV", "value": f"{iv * 100:.2f}%", "highlight": True},
            ],
            "call": f"qm.derivatives.implied_vol({f('price')}, {f('S')}, {f('K')}, {f('r')}, {f('T')}, 'call')",
        }
    if fid == "7.5":
        pnl = float(qm.derivatives.gamma_pnl(f("gamma_"), f("S"), f("realized_vol"), f("implied_vol_"), f("dt")))
        be = float(qm.derivatives.breakeven_move(f("implied_vol_"), f("S"), f("dt")))
        return {
            "results": [
                {"label": "Gamma-Theta 净盈亏", "value": f"{pnl:+.4f}", "highlight": True},
                {"label": "盈亏平衡单期波幅 ±ΔS", "value": f"±{be:.3f}（±{be / f('S') * 100:.2f}%）"},
            ],
            "call": f"qm.derivatives.gamma_pnl({f('gamma_')}, {f('S')}, {f('realized_vol')}, {f('implied_vol_')}, {f('dt')})",
        }
    if fid == "8.1":
        er = float(qm.risk.capm_expected_return(f("beta_i"), f("rf"), f("market_return")))
        return {
            "results": [
                {"label": "CAPM 预期收益率 E[R_i]", "value": f"{er * 100:.2f}%", "highlight": True},
            ],
            "call": f"qm.risk.capm_expected_return({f('beta_i')}, {f('rf')}, {f('market_return')})",
        }
    if fid == "8.3":
        sr = float(qm.risk.annualize_sharpe(f("sr_period"), f("periods_per_year")))
        return {
            "results": [
                {"label": "年化夏普比率", "value": f"{sr:.3f}", "highlight": True},
            ],
            "call": f"qm.risk.annualize_sharpe({f('sr_period')}, {f('periods_per_year')})",
        }
    if fid == "8.4":
        kf = float(qm.risk.kelly_bet_fraction(f("p"), f("b")))
        return {
            "results": [
                {"label": "满凯利最优仓位 f*", "value": f"{kf * 100:.2f}%", "highlight": True},
                {"label": "实战推荐半凯利（0.5 f*）", "value": f"{max(0.0, kf * 0.5) * 100:.2f}%"},
            ],
            "call": f"qm.risk.kelly_bet_fraction({f('p')}, {f('b')})",
        }
    if fid == "8.5":
        var = float(qm.risk.parametric_var(f("sigma"), f("value"), f("confidence")))
        es = float(qm.risk.parametric_es(f("sigma"), f("value"), f("confidence")))
        return {
            "results": [
                {"label": f"{f('confidence') * 100:.0f}% 在险价值 VaR", "value": f"${var:,.0f}", "highlight": True},
                {"label": f"{f('confidence') * 100:.0f}% 预期亏空 ES (CVaR)", "value": f"${es:,.0f}"},
            ],
            "call": f"qm.risk.parametric_var({f('sigma')}, {f('value')}, {f('confidence')})",
        }
    if fid == "9.1":
        mid = float(qm.microstructure.mid_price(f("bid"), f("ask")))
        bps = float(qm.microstructure.spread_bps(f("bid"), f("ask")))
        return {
            "results": [
                {"label": "中间价 Mid / 价差 Spread", "value": f"{mid:.4f}   ·   {bps:.2f} bps", "highlight": True},
                {"label": "单边半价差成本", "value": f"{bps / 2:.2f} bps"},
            ],
            "call": f"qm.microstructure.spread_bps({f('bid')}, {f('ask')})",
        }
    if fid == "9.2":
        imb = float(qm.microstructure.book_imbalance(f("bid_size"), f("ask_size")))
        wmid = float(qm.microstructure.weighted_mid(f("bid"), f("ask"), f("bid_size"), f("ask_size")))
        return {
            "results": [
                {"label": "订单簿失衡度 I", "value": f"{imb:.4f}（买盘占 {imb * 100:.1f}%）", "highlight": True},
                {"label": "加权中间价 Weighted Mid", "value": f"{wmid:.4f}"},
            ],
            "call": f"qm.microstructure.weighted_mid({f('bid')}, {f('ask')}, {f('bid_size')}, {f('ask_size')})",
        }
    if fid == "9.3":
        imp = float(qm.microstructure.sqrt_impact(f("sigma"), f("order_size"), f("daily_volume"), f("y")))
        return {
            "results": [
                {"label": "预计价格冲击 ΔP / P", "value": f"{imp * 100:.3f}%（{imp * 10000:.1f} bps）", "highlight": True},
            ],
            "call": f"qm.microstructure.sqrt_impact({f('sigma')}, {f('order_size')}, {f('daily_volume')}, {f('y')})",
        }
    if fid == "9.5":
        bid_q, ask_q = qm.microstructure.as_quotes(
            f("mid"), f("inventory"), f("gamma"), f("sigma"), f("time_left"), f("k")
        )
        r_price = float(qm.microstructure.reservation_price(f("mid"), f("inventory"), f("gamma"), f("sigma"), f("time_left")))
        sp = float(qm.microstructure.optimal_spread(f("gamma"), f("sigma"), f("time_left"), f("k")))
        return {
            "results": [
                {"label": "最优做市双边报价 (Bid / Ask)", "value": f"{float(bid_q):.3f}  /  {float(ask_q):.3f}", "highlight": True},
                {"label": "保留价 r / 最优价差 δ", "value": f"r = {r_price:.3f}   ·   δ = {sp:.3f}"},
            ],
            "call": f"qm.microstructure.as_quotes({f('mid')}, {f('inventory')}, {f('gamma')}, {f('sigma')}, {f('time_left')}, {f('k')})",
        }
    if fid == "10.3":
        emax = float(qm.research.expected_max_sharpe(i("n_trials"), f("sr_std")))
        return {
            "results": [
                {"label": "随机策略期望最大夏普 SR₀", "value": f"{emax:.3f}", "highlight": True},
            ],
            "call": f"qm.research.expected_max_sharpe({i('n_trials')}, {f('sr_std')})",
        }
    if fid == "10.4":
        tp, fp, fn = i("tp"), i("fp"), i("fn")
        p = float(qm.research.precision(tp, fp))
        r = float(qm.research.recall(tp, fn))
        f1 = float(qm.research.f1_score(tp, fp, fn))
        return {
            "results": [
                {"label": "精确率 P / 召回率 R", "value": f"P = {p * 100:.2f}%   ·   R = {r * 100:.2f}%", "highlight": True},
                {"label": "F1 分数", "value": f"{f1:.4f}"},
            ],
            "call": f"qm.research.f1_score({tp}, {fp}, {fn})",
        }

    raise ValueError(f"暂不支持公式 {fid} 的在线试算")


CONTENT_CACHE = build_content_payload()


class QuantMathHandler(BaseHTTPRequestHandler):
    server_version = "QuantMathCN/1.0"

    def log_message(self, format: str, *args: Any) -> None:
        # 简洁日志，避免刷屏
        pass

    def _send_json(self, data: Any, status: int = HTTPStatus.OK) -> None:
        raw = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(raw)

    def _serve_file(self, file_path: Path) -> None:
        try:
            resolved = file_path.resolve()
            resolved.relative_to(WEB_DIR.resolve())
        except ValueError:
            self.send_error(HTTPStatus.FORBIDDEN)
            return

        if not resolved.is_file():
            self.send_error(HTTPStatus.NOT_FOUND)
            return

        ctype, _ = mimetypes.guess_type(str(resolved))
        if ctype is None:
            ctype = "application/octet-stream"
        if ctype.startswith(("text/", "application/javascript", "application/json", "image/svg+xml")):
            ctype = f"{ctype}; charset=utf-8"

        data = resolved.read_bytes()
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path

        if path == "/api/content":
            self._send_json(CONTENT_CACHE)
            return

        if path == "/" or path == "":
            self._serve_file(WEB_DIR / "index.html")
            return

        self._serve_file(WEB_DIR / path.lstrip("/"))

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path != "/api/calc":
            self.send_error(HTTPStatus.NOT_FOUND)
            return

        length = int(self.headers.get("Content-Length", "0"))
        if length <= 0 or length > 65536:
            self._send_json({"error": "请求体无效或过大"}, HTTPStatus.BAD_REQUEST)
            return

        try:
            payload = json.loads(self.rfile.read(length).decode("utf-8"))
            fid = str(payload.get("formula_id", "")).strip()
            params = payload.get("params", {})
            if not isinstance(params, dict):
                raise ValueError("params 必须是对象")
            result = run_calculator(fid, params)
            self._send_json(result, HTTPStatus.OK)
        except (ValueError, KeyError, ZeroDivisionError) as exc:
            self._send_json({"error": str(exc)}, HTTPStatus.BAD_REQUEST)
        except Exception:
            self._send_json({"error": "计算失败，请检查输入参数范围"}, HTTPStatus.BAD_REQUEST)


def main() -> None:
    parser = argparse.ArgumentParser(description="量化交易数学中文交互式速查表本地服务")
    parser.add_argument("--host", default="127.0.0.1", help="监听地址（默认 127.0.0.1）")
    parser.add_argument("--port", type=int, default=int(os.environ.get("PORT", "8000")), help="监听端口（默认 8000）")
    args = parser.parse_args()

    httpd = ThreadingHTTPServer((args.host, args.port), QuantMathHandler)
    print(f"量化交易数学中文速查表已启动：http://{args.host}:{args.port}", flush=True)
    print(
        f"已加载 {CONTENT_CACHE['stats']['levels']} 个关卡、"
        f"{CONTENT_CACHE['stats']['formulas']} 个公式、"
        f"{CONTENT_CACHE['stats']['calculators']} 个实时 qtmath 计算器。",
        flush=True,
    )
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n服务已停止。")
    finally:
        httpd.server_close()


if __name__ == "__main__":
    main()
