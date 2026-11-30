> 📊 **free trading signals — daily picks** · [daily picks](https://194-242-56-10.sslip.io/m/gh)

<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.png">
  <img alt="量化交易机器人背后的完整数学：10 个关卡、50 个核心公式、148 个已测 Python 函数与 31 个在线试算器" src="assets/banner-light.png" width="100%">
</picture>

<br/>

**面向中文开发者的量化交易数学全书：10 个关卡、50 个核心公式、148 个已测 Python 函数与 31 个实时试算器**

<p>
  <a href="https://github.com/natelindev/quant-trading-math-zh/actions/workflows/tests.yml"><img alt="Tests" src="https://github.com/natelindev/quant-trading-math-zh/actions/workflows/tests.yml/badge.svg"></a>
  <a href="https://github.com/natelindev/quant-trading-math-zh/stargazers"><img alt="GitHub Stars" src="https://img.shields.io/github/stars/natelindev/quant-trading-math-zh?style=flat-square&logo=github&color=2563eb"></a>
  <img alt="核心公式" src="https://img.shields.io/badge/核心公式-50_个-2563eb?style=flat-square">
  <img alt="Python函数" src="https://img.shields.io/badge/Python_函数-148_个-2563eb?style=flat-square&logo=python&logoColor=white">
  <img alt="在线试算器" src="https://img.shields.io/badge/在线试算器-31_个-d97706?style=flat-square">
  <img alt="单元测试" src="https://img.shields.io/badge/单元测试-205_passed-16a34a?style=flat-square">
  <a href="LICENSE"><img alt="MIT License" src="https://img.shields.io/badge/License-MIT-1f2937?style=flat-square"></a>
</p>

<p>
  <a href="https://natelindev.github.io/quant-trading-math-zh/">
    <img alt="在线体验中文交互式速查表与 31 个实时试算器" src="https://img.shields.io/badge/🌐_在线体验-中文交互速查表_+_31_个试算器-f59e0b?style=for-the-badge">
  </a>
</p>

<p>
  <a href="#-10-大数学关卡目录">📖 10 大关卡目录</a> ·
  <a href="#-中文交互式速查表与在线试算器">🧮 交互速查表</a> ·
  <a href="#-python-函数库快速上手">🐍 Python 快速上手</a> ·
  <a href="#-配合-ai-学习与写策略">🤖 AI 导师模式</a> ·
  <a href="#-你的学习路径与避坑指南">🧭 学习路线</a>
</p>

</div>

---

## 🎯 这是什么？你将收获什么？

想做量化交易、写自动化交易机器人或准备量化面试（Quant Researcher / Trader / Dev / Risk），却总是在零散的教材和黑箱代码之间来回打转？

本仓库把**量化交易真正会用到的核心数学**浓缩为 **10 个由浅入深的关卡、50 个核心公式**，并且每一个公式都拒绝“只扔一个干巴巴的符号”，而是完整提供：

- 🧠 **一句话直觉**：抛开晦涩证明，先用大白话讲清公式本质
- 💰 **实战如何赚钱**：拆解真实交易场景与**逐步数字算例**（不跳步）
- 🎯 **量化面试考法**：精选高频面试原题，答案默认折叠，方便自测刷题
- 🧮 **31 个实时交互试算器**：打开网页调参数，秒算凯利仓位、Black-Scholes、希腊字母、VaR、半衰期、做市报价
- 🐍 **148 个经过测试的 Python 函数**：仅依赖 `numpy` 与 `scipy`，可直接导入任意回测引擎或实盘交易系统（速查表中每一个数字均由 **205 个单元测试 + 147 个 Doctest** 严格验证）

---

## 🗺️ 一图看懂全部 10 关 50 公式

<p align="center">
  <a href="assets/quant-math-sheet.png">
    <img src="assets/quant-math-sheet.png" alt="量化交易机器人背后的完整数学体系：10 个关卡 50 个核心公式中文高清速查长图" width="520">
  </a>
  <br/>
  <sub>👆 点击上方图片可查看 / 保存 <strong>2048px 超清中文速查长图</strong></sub>
</p>

## 📖 10 大数学关卡目录

| 关卡 | 核心问题 | 5 个核心公式 | 详细教程 | Python 源码 |
|:-:|---|---|---|---|
| **第 1 关** | *不确定性的语言* | 贝叶斯定理 · 期望线性性 · 方差 · 全期望公式 · 核心概率分布 | [概率论](levels/01-probability/README.md) | [`level01_probability.py`](qtmath/level01_probability.py) |
| **第 2 关** | *是真的规律，还是噪音？* | 标准误 · 夏普 t 统计量 · OLS 回归 · 相关系数与 R² · 多重检验 | [统计学](levels/02-statistics/README.md) | [`level02_statistics.py`](qtmath/level02_statistics.py) |
| **第 3 关** | *万物如何联动* | 协方差矩阵 · 组合方差 · 特征值与 PCA · 矩阵求逆与条件数 · 收缩估计 | [线性代数](levels/03-linear-algebra/README.md) | [`level03_linear_algebra.py`](qtmath/level03_linear_algebra.py) |
| **第 4 关** | *寻找最优决策* | 泰勒展开 · 梯度下降 · 拉格朗日乘数法 · 均值-方差权重 · 凸性与琴生不等式 | [微积分与最优化](levels/04-calculus-optimization/README.md) | [`level04_calculus_optimization.py`](qtmath/level04_calculus_optimization.py) |
| **第 5 关** | *市场有时是有记忆的* | 对数收益率 · 自相关 · 平稳性检验 (ADF) · 协整与半衰期 · GARCH(1,1) | [时间序列](levels/05-time-series/README.md) | [`level05_time_series.py`](qtmath/level05_time_series.py) |
| **第 6 关** | *随机路径的数学* | 随机游走 · 布朗运动 · 几何布朗运动 (GBM) · 伊藤引理 · 鞅与赌徒破产 | [随机微积分](levels/06-stochastic-calculus/README.md) | [`level06_stochastic_calculus.py`](qtmath/level06_stochastic_calculus.py) |
| **第 7 关** | *为未来定价* | Black-Scholes · 看涨-看跌平价 · 希腊字母 (Greeks) · 隐含波动率 · Gamma 盈亏 | [衍生品](levels/07-derivatives/README.md) | [`level07_derivatives.py`](qtmath/level07_derivatives.py) |
| **第 8 关** | *下注多少，最多会亏多少* | CAPM · Fama-French 三因子 · 夏普比率 · 凯利公式 · VaR、ES 与最大回撤 | [投资组合与风险管理](levels/08-portfolio-risk/README.md) | [`level08_portfolio_risk.py`](qtmath/level08_portfolio_risk.py) |
| **第 9 关** | *优势是如何流失的* | 买卖价差与中间价 · 订单簿失衡 · 平方根冲击 · VWAP/TWAP 与落差 · Avellaneda-Stoikov | [市场微观结构与执行](levels/09-microstructure-and-execution/README.md) | [`level09_microstructure.py`](qtmath/level09_microstructure.py) |
| **第 10 关** | *不自欺欺人的艺术* | 回测偏差 · 滚动前向验证 · 紧缩夏普比率 · 精确率/召回率/F1 · 状态模型 (HMM) | [量化研究与机器学习](levels/10-research-ml/README.md) | [`level10_research_ml.py`](qtmath/level10_research_ml.py) |

---

## 🧭 你的学习路径与避坑指南

| 你的目标角色 | 推荐重点路线 |
|---|---|
| 🌱 **量化初学者** | `1 → 2 → 3 → 4`，然后立刻亲手写一个最简回测 |
| 📈 **系统化 / 趋势与统计套利交易员** | 基础之上重点学 `5 → 8 → 9 → 10` |
| 🎢 **期权与波动率交易员** | 重点攻克 `6 → 7`，再配合 `8` 做风控 |
| 🔬 **量化研究员（Quant Researcher）** | 重中之重：`1、2、5、10`（第 10 关决定前面的一切是否真实有效） |
| 💻 **量化开发工程师（Quant Developer）** | `1–3、9` + 扎实的低延迟与工程实现能力 |
| ⚡ **量化交易员（Quant Trader）** | `1、7、8、9` |
| 🛡️ **风险量化分析师（Risk Quant）** | `2、3、5、8` |

> [!TIP]
> **给新手的三条避坑建议：**
> 1. **不要一上来死磕第 6 关随机微积分**：除非你专攻期权定价，否则先吃透 **第 1、2、8、10 关**，能帮你避开 90% 的回测过拟合与爆仓陷阱。
> 2. **第 2 关与第 10 关是“照妖镜”**：实盘中绝大多数漂亮的回测曲线，用夏普 t 统计量、多重检验和紧缩夏普比率一测就会原形毕露。
> 3. **边算边学，不要只用眼睛看**：点击网页里的试算器改动参数（比如把凯利胜率从 0.55 改到 0.51，或者把多重检验次数从 1 改到 50），建立数字肌肉记忆。

---

## 🌐 中文交互式速查表与在线试算器

本仓库内置了完整的**中文交互式速查表网页**（位于 [`web/`](web/)），支持：
- **4 大岗位一键筛选关卡** & **全文搜索**（快捷键 `/`）
- **50 张公式卡片点击即看详情**：LaTeX 排版公式、逐步算例、可折叠面试解析、一键复制 Python 代码
- **31 个实时试算器**：本地运行时直连 Python `qtmath`（numpy + scipy），纯静态部署到 GitHub Pages 时自动切换为 100% 数值一致的前端计算引擎
- **学习进度本地打卡**（`localStorage` 持久化）+ **明暗主题切换** + **一键复制 AI 导师提示词**

### 方式一：直接在线使用（零安装、免费）

👉 **[打开中文交互式速查表（GitHub Pages）](https://natelindev.github.io/quant-trading-math-zh/)**

### 方式二：本地一键启动（直连 Python `qtmath`）

```bash
git clone https://github.com/natelindev/quant-trading-math-zh.git && cd quant-trading-math-zh
pip install -e .
python serve.py
# 浏览器打开 http://127.0.0.1:8000
```

---

## 🐍 Python 函数库快速上手

仅依赖 `numpy` 与 `scipy`，可直接导入任何交易系统、回测引擎或量化研究脚本：

```bash
pip install git+https://github.com/natelindev/quant-trading-math-zh
```

```python
import qtmath as qm

qm.kelly_fraction(p=0.55, b=1.0)                             # 0.10   55% 胜率、1:1 赔率时满凯利下注 10%
qm.black_scholes_call(S=100, K=100, r=0.05, sigma=0.2, T=1)  # 10.45  经典欧式看涨期权理论价
qm.sharpe_t_stat(0.2, 36)                                    # 1.2    3 年内月度夏普 0.2 并不具有统计显著性
qm.prob_at_least_one_false_win(20)                           # 0.64   5% 显著性下做 20 次回测：64% 概率出现伪胜者
qm.parametric_var(sigma=0.02, value=1_000_000)               # 32897  100 万美元、2% 日波动率下的 1 日 95% VaR
qm.research.expected_max_sharpe(50, 0.5)                     # 1.14   50 个随机策略中最幸运的那个“看起来”就有这么高
```

每个关卡同时也作为子模块导出：`qm.probability`、`qm.statistics`、`qm.linear_algebra`、`qm.optimization`、`qm.time_series`、`qm.stochastic`、`qm.derivatives`、`qm.risk`、`qm.microstructure`、`qm.research`。

### 运行全部校验测试

```bash
pytest -q                      # 205 passed（单元测试）
pytest --doctest-modules qtmath -q   # 147 passed（文档示例测试）
```

---

## 🤖 配合 AI 学习与写策略

- **AI 私教 / 面试官模式**：将 [`data/tutor-prompt.txt`](data/tutor-prompt.txt) 全文粘贴给 ChatGPT、Claude、Gemini、DeepSeek 或 Grok。AI 会先询问你的目标岗位，逐关讲解、拆解算例、提出面试题并对你的作答逐行批改。
- **AI Coding Agent 技能模式**：将 [`skills/quant-trading-math/SKILL.md`](skills/quant-trading-math/SKILL.md) 交给你的编程 Agent，强制它停止“拍脑袋心算”，所有仓位、风控、期权与回测统计一律调用经过测试的 `qtmath` 函数。
- **结构化数据集**：全部 50 个公式的中文结构化数据见 [`data/formulas.json`](data/formulas.json) 与 [`data/formulas.csv`](data/formulas.csv)，方便二次开发、导入 Anki/Notion 或构建知识库。

---

## 📚 免费进阶学习资源

- **MIT OCW 18.S096** — 金融数学应用（Mathematics with Applications in Finance）
- **3Blue1Brown** — 线性代数与微积分的本质（极佳的几何直觉）
- **Khan Academy** — 概率论与统计学基础
- **Kenneth French Data Library** — 免费公开的经典多因子历史数据
- **StatQuest** — 可视化讲解统计学与机器学习核心直觉

---

## 🤝 参与贡献

欢迎通过 Issue 或 Pull Request 一起完善中文量化数学资料：
- 修正公式解释、翻译措辞或算例细节
- 为剩余公式补充更多在线试算器或可视化图表（运行 `python scripts/build_static.py` 即可同步静态数据，运行 `python scripts/render_assets.py` 可重新生成中文高清图片）

---

## ⚖️ 开源协议、来源说明与免责声明

- **来源说明**：本项目基于 [`51bodila/quant-trading-math`](https://github.com/51bodila/quant-trading-math)（MIT 协议）进行完整简体中文汉化，并在此基础上新增了**中文交互式速查表网页（支持 GitHub Pages 纯静态部署）**、**31 个实时试算器**以及**中文高清 Banner 与速查长图**。
- **开源协议**：遵循 [MIT License](LICENSE)，已按协议保留原版权声明。
- **免责声明**：本项目仅用于学习与研究交流，**不构成任何投资或财务建议**。金融市场交易存在亏损风险，请务必在模拟盘充分验证后再考虑实盘。


---

### 📡 Follow

free trading signals — daily picks → https://194-242-56-10.sslip.io/m/gh
