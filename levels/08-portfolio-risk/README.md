[首页](../../README.md) · 第 8 关（共 10 关）

# 第 8 关 · 投资组合与风险管理

*下注多少，最多会亏多少*

行业常用工具：numpy、cvxpy

**适用人群：** 量化交易员、风险量化分析师。

代码：[`qtmath/level08_portfolio_risk.py`](../../qtmath/level08_portfolio_risk.py) · 测试：[`tests/test_level08.py`](../../tests/test_level08.py)

---

### 8.1 CAPM（资本资产定价模型）

$$E[R_i] = r_f + \beta_i \left(E[R_m] - r_f\right), \qquad \beta_i = \frac{\mathrm{Cov}(R_i, R_m)}{\mathrm{Var}(R_m)}$$

**含义。** 仅仅因为承担市场风险而理应获得的预期收益率。

**实战如何赚钱。** 将真正的超额收益（Alpha）与单纯的大盘敞口（Beta）剥离开来。
计算示例：无风险利率 3%，市场收益率 8%，Beta 为 1.5。
1. 市场风险溢价 = 8% - 3% = 5%。
2. 预期收益率 = 3% + 1.5 × 5% = 10.5%。
3. 如果你实际赚了 12%，那么 Alpha = 12% - 10.5% = 1.5%。其余部分只是承担大盘风险换来的。

**面试考法。** 什么是 Beta？什么是 Alpha？

<details><summary>查看答案</summary>

Beta 度量资产随大盘波动的敏感程度，等于资产与大盘的协方差除以大盘方差。Beta 为 1.5 意味着大盘每波动 1%，该资产往往同步波动 1.5%。Alpha 是扣除 Beta 所能解释的收益之后剩下的部分，即实际收益率减去 CAPM 预期收益率。计算过程：12% - (3% + 1.5 × 5%) = 1.5%。

</details>

**代码示例**
```python
from qtmath.level08_portfolio_risk import capm_expected_return, alpha

exp = capm_expected_return(1.5, 0.03, 0.08)
print(round(exp, 4))                         # 0.105
print(round(alpha(0.12, 1.5, 0.03, 0.08), 4))  # 0.015
```

### 8.2 Fama-French 三因子模型

$$R_i - r_f = \alpha + b\ \mathrm{MKT} + s\ \mathrm{SMB} + h\ \mathrm{HML} + \varepsilon$$

**含义。** 市场、规模和价值三个因子就能解释股票收益的很大一部分。

**实战如何赚钱。** 检验你以为的“Alpha”是不是只是偷偷押注了小盘股或价值股风格。
计算示例：某基金的因子载荷为 b = 1、s = 0.5、h = 0.3。本月因子收益为：MKT 6%、SMB 2%、HML 3%。
1. 市场贡献：1 × 6% = 6%。
2. 规模贡献：0.5 × 2% = 1%。
3. 价值贡献：0.3 × 3% = 0.9%。
4. 三因子合计解释 = 7.9%。只有超出 7.9% 的那部分才能算真正的 Alpha。

**面试考法。** 说出这三个因子的名称以及各自刻画的风险溢价。

<details><summary>查看答案</summary>

MKT 是市场收益率减去无风险利率，刻画整体市场风险。SMB（Small Minus Big，小盘减大盘）是小市值股票减去大市值股票的收益差，刻画规模溢价。HML（High Minus Low，高估值比减低估值比）是高账面市值比（价值股）减去低账面市值比（成长股）的收益差，刻画价值溢价。将你的超额收益对这三个因子做回归，即可得到因子载荷 b、s、h 以及截距项 Alpha。

</details>

**代码示例**
```python
from qtmath.level08_portfolio_risk import fama_french_expected_excess

x = fama_french_expected_excess(0.0, 1.0, 0.5, 0.3, 0.06, 0.02, 0.03)
print(round(x, 4))  # 0.079
# 使用真实数据时：ols_factor_loadings(excess_returns, factors) -> [alpha, b, s, h]
```

### 8.3 夏普比率

$$SR = \frac{R - r_f}{\sigma}, \qquad SR_{year} = SR_{day} \times \sqrt{252}$$

**含义。** 单位风险所换取的超额收益。

**实战如何赚钱。** 日夏普 0.1 约等于年化夏普 1.59。
1. 一年大约有 252 个交易日。
2. sqrt(252) 约等于 15.87。
3. 0.1 × 15.87 = 1.587，四舍五入为 1.59。

**面试考法。** 为什么一个高夏普比率的策略依然可能爆仓？

<details><summary>查看答案</summary>

夏普比率只看均值和标准差，完全忽略了肥尾、偏度和隐性尾部风险。例如“卖保险”类策略（如做空期权）平时持续稳定地赚小钱，净值曲线极其平滑、夏普比率很高，但一旦遇到极端行情就会遭遇一次毁灭性巨亏。此外，杠杆也会掩盖风险：即便策略夏普很高，只要仓位和杠杆过高，一次剧烈不利波动就足以清零。

</details>

**代码示例**
```python
from qtmath.level08_portfolio_risk import annualize_sharpe

print(round(annualize_sharpe(0.1), 2))  # 1.59
# 从收益率序列计算：sharpe_ratio(daily_returns, rf=0.0)
```

### 8.4 凯利公式

$$f^* = \frac{bp - q}{b}, \qquad f^* = \frac{\mu - r}{\sigma^2}$$

**含义。** 使长期复利增长率最大化的最优下注比例。

**实战如何赚钱。** 胜率 p = 0.55、1 比 1 赔率时：全凯利下注 10%，但大多数专业交易员只下半凯利。
1. 胜率 p = 0.55，因此败率 q = 1 - 0.55 = 0.45。1 比 1 赔率意味着 b = 1。
2. f* = (1 × 0.55 - 0.45) / 1 = 0.10，即投入 10% 的资金。
3. 半凯利是 5%：牺牲一小部分长期增速，换来大幅收窄的净值波动。

**面试考法。** 为什么实战中直接用全凯利（Full Kelly）非常危险？

<details><summary>查看答案</summary>

凯利公式假设你精确知道胜率 p 和赔率。但在真实交易中，优势是通过噪声数据估计出来的；一旦高估了优势导致下注超过真实凯利比例，不仅会拉低长期增长率，还可能引发极深回撤。即便参数完全准确，全凯利的净值回撤和波动也大得惊人。实战中采用半凯利（Half Kelly），可以保留约四分之三的长期增长率，同时把风险和波动大幅压低。

</details>

**代码示例**
```python
from qtmath.level08_portfolio_risk import kelly_bet_fraction

f = kelly_bet_fraction(0.55, 1.0)
print(round(f, 4), round(f / 2, 4))  # 0.1 0.05
# 连续时间版本：kelly_continuous(mu, rf, sigma)
```

### 8.5 VaR、ES 与最大回撤

$$\mathrm{VaR}_{95} = 1.645\ \sigma V, \qquad \mathrm{ES}_{95} = \frac{\sigma\ \varphi(1.645)}{0.05}\ V$$

**含义。** 糟糕交易日的亏损门槛（VaR），以及跌破该门槛后的平均亏损（ES）。

**实战如何赚钱。** 100 万美元组合、日波动率 2%：VaR 为 3.29 万美元，ES 为 4.13 万美元。最大回撤（Max DD）等于净值从阶段高点到后续低点的最大跌幅。
1. VaR = 1.645 × 0.02 × 1,000,000 = $32,900，即 95% 的交易日亏损不会超过这个数。
2. phi(1.645) 约等于 0.1031，因此 ES = 0.02 × 0.1031 / 0.05 × 1,000,000 ≈ $41.3k。
3. 最大回撤：对于净值序列 100、120、90、110、80、130，最惨的下跌是从 120 跌到 80，幅度为 40/120 = 33.3%。

**面试考法。** 为什么单靠 VaR 来衡量风险是不够的？

<details><summary>查看答案</summary>

VaR 只告诉你最差 5% 情况的起点在哪里，却完全没说跌破之后会亏多惨。两个投资组合可能拥有完全相同的 VaR，但在尾部区域的实际亏损天差地别。ES（预期亏空，即超过 VaR 后的平均亏损）补上了尾部严重程度的信息，而最大回撤则刻画了资金曲线在时间路径上承受的痛苦。此外，正态分布假设下的参数法 VaR 还会系统性低估肥尾风险。

</details>

**代码示例**
```python
from qtmath.level08_portfolio_risk import parametric_var, parametric_es, max_drawdown

print(round(parametric_var(0.02, 1_000_000)))  # 32897
print(round(parametric_es(0.02, 1_000_000)))   # 41254
print(round(max_drawdown([100, 120, 90, 110, 80, 130]), 4))  # 0.3333
```

---

## 用 AI 练习

把下面这段提示词粘贴到 Grok Bot、ChatGPT、Claude 或 Gemini 中：

```text
你是一名量化面试官。请就以下 5 个公式逐一考我，每次只出一道题：
1. CAPM（Beta 与 Alpha）
2. Fama-French 三因子模型（MKT、SMB、HML）
3. 夏普比率（以及用 sqrt(252) 年化）
4. 凯利公式（以及为什么实战常用半凯利）
5. VaR、预期亏空（ES）与最大回撤
每次只问 1 题并等我回答，然后告诉我是否答对，一步步展示正确计算过程，
并附上一条简短实战提示。尽量用方便心算的小数字。
全部 5 题结束后，告诉我最应该优先复习哪一个。
```

[上一关：第 7 关](../07-derivatives/README.md) · [下一关：第 9 关](../09-microstructure-and-execution/README.md)
