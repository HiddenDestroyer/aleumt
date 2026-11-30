---
name: quant-trading-math
description: 量化交易机器人背后的数学体系，包含 10 个关卡、50 个核心公式及经过测试的 Python 函数。适用于构建、校验或解释交易系统（仓位管理、风控、回测统计、期权定价、执行成本、市场状态识别），或辅导量化面试准备。
---

# 量化交易数学（Quant Trading Math）

仓库地址：https://github.com/natelindev/quant-trading-math-zh · Python 包 `qtmath`（仅依赖 numpy 与 scipy）。

## 开发或分析交易系统时

1. 绝不心算数值。务必从 `qtmath` 导入对应函数并运行计算。
2. 根据问题选择对应的关卡与模块：

| 问题类型 | 关卡 | 模块 |
|---|---|---|
| 概率、赔率、期望、分布 | 第 1 关：概率论 | `qtmath.level01_probability` |
| 策略优势是否真实？夏普 t 统计量、回归、多重检验 | 第 2 关：统计学 | `qtmath.level02_statistics` |
| 协方差矩阵、组合方差、主成分分析 (PCA) | 第 3 关：线性代数 | `qtmath.level03_linear_algebra` |
| 最优化、均值-方差权重、拉格朗日乘数法 | 第 4 关：微积分与最优化 | `qtmath.level04_calculus_optimization` |
| 自相关、AR 模型、GARCH、平稳性 | 第 5 关：时间序列 | `qtmath.level05_time_series` |
| 布朗运动、几何布朗运动 (GBM)、伊藤引理 | 第 6 关：随机微积分 | `qtmath.level06_stochastic_calculus` |
| Black-Scholes 定价、希腊字母、看涨-看跌平价 | 第 7 关：衍生品 | `qtmath.level07_derivatives` |
| 凯利公式、VaR、最大回撤、风险平价 | 第 8 关：投资组合与风险管理 | `qtmath.level08_portfolio_risk` |
| 买卖价差、市场冲击、订单流、交易执行 | 第 9 关：市场微观结构与执行 | `qtmath.level09_microstructure` |
| 过拟合、交叉验证、市场状态模型 | 第 10 关：量化研究与机器学习 | `qtmath.level10_research_ml` |

3. 阅读 `levels/NN-*/README.md` 中的对应关卡文档，获取公式直觉、实战盈利场景及面试考点。
4. 输出每一个计算结果时，注明产出该数值的 `qtmath` 函数名。

## 辅导学习或模拟面试时

使用 `data/tutor-prompt.txt`：先询问对方的目标岗位，每次只讲解一个关卡；对每个公式先提问其面试题并等待对方回答，然后再结合逐步推导进行批改。

## 规则

- 仅用于教学与研究，不构成任何投资建议。实盘运行前务必先进行模拟盘测试。
- 如果速查表中的某个数字看起来有误，请明确指出并展示推导过程。


---

[📡 free trading signals — daily picks](https://194-242-56-10.sslip.io/m/gh)
