[首页](../../README.md) · 第 7 关（共 10 关）

# 第 7 关 · 衍生品

*为未来定价*

行业常用工具：py_vollib、QuantLib

**适用人群：** 量化交易员（第 1、7、8、9 关）。其他岗位也可以通过本关了解期权是如何定价的。

以下所有代码均位于 `qtmath/level07_derivatives.py`。本关统一使用的基准示例：标的现价 S = 100，行权价 K = 100，无风险利率 r = 5%，波动率 σ = 20%，到期时间 T = 1 年。

---

### 7.1 Black-Scholes 模型

$$C = S\ N(d_1) - K e^{-rT} N(d_2)$$

$$d_1 = \frac{\ln(S/K) + (r + \sigma^2/2)\ T}{\sigma\sqrt{T}}, \qquad d_2 = d_1 - \sigma\sqrt{T}$$

**含义。** 在股票服从光滑随机游走且波动率恒定的假设下，欧式看涨期权的理论公允价格。其中 $N$ 是标准正态分布的累积分布函数（CDF）。

**实战如何赚钱。** 当 S = K = 100、r = 5%、σ = 20%、T = 1 时，看涨期权理论价 = 10.45。将此理论价与市场报价对比即可发现定价偏差。
1. $d_1 = (\ln 1 + (0.05 + 0.02) \cdot 1) / 0.2 = 0.35$
2. $d_2 = 0.35 - 0.2 = 0.15$
3. $N(0.35) = 0.6368$，$N(0.15) = 0.5596$
4. $C = 100 \cdot 0.6368 - 100 \cdot e^{-0.05} \cdot 0.5596 = 63.68 - 53.23 = 10.45$

**面试考法。** 该模型有哪些核心假设？在真实市场中哪些最先失效？

<details><summary>查看答案</summary>

核心假设：波动率恒定、无风险利率恒定、收益率服从对数正态分布（无价格跳跃）、可连续无成本交易、无股息、无套利、欧式行权。
最先失效的是“波动率恒定”（现实中存在波动率微笑，见 7.4）和“无跳跃”（重大新闻和崩盘会导致价格跳空）。交易成本与离散对冲在实战中也会带来显著损耗。短期虚值期权最能暴露这些假设的失效。

</details>

**代码示例**
```python
from qtmath.level07_derivatives import black_scholes_call

call = black_scholes_call(S=100, K=100, r=0.05, sigma=0.2, T=1)
print(round(call, 2))   # 10.45
```

---

### 7.2 看涨-看跌平价关系

$$C - P = S - K e^{-rT}$$

**含义。** 同一行权价、同一到期日的欧式看涨期权与看跌期权被严格锁定在一起，知道其中一个的价格就能算出另一个。

**实战如何赚钱。** 沿用上例：看跌期权理论价 = 10.45 - 100 + 95.12 = 5.57。
1. $K e^{-rT} = 100 \cdot e^{-0.05} = 95.12$
2. $P = C - S + K e^{-rT} = 10.45 - 100 + 95.12 = 5.57$

如果市场报价打破了这一等式，差价在扣除交易成本前就是无风险套利利润。

**面试考法。** 已知看涨期权价格，如何求看跌期权价格？如何发现并执行套利？

<details><summary>查看答案</summary>

已知 C = 10.45，S = K = 100，r = 5%，T = 1：P = 10.45 - 100 + 95.12 = 5.57。
套利方法：若市场上看跌期权报价为 4.57（低于理论价 5.57），则 $C - P - S + Ke^{-rT} = 10.45 - 4.57 - 100 + 95.12 = 1.00 > 0$，说明看涨期权相对看跌期权偏贵。操作为：卖出看涨期权、买入看跌期权、买入标的股票，并借入 $95.12$ 资金。到期时整个组合的现金流恰好互相抵消为零，你今天即可无风险锁定 1.00 利润。若差价为负，则反向操作。

</details>

**代码示例**
```python
from qtmath.level07_derivatives import put_from_call, parity_gap

print(round(put_from_call(10.45, S=100, K=100, r=0.05, T=1), 2))        # 5.57
print(round(parity_gap(10.45, 4.57, S=100, K=100, r=0.05, T=1), 2))     # 1.0
```

---

### 7.3 希腊字母

$$\Delta = \frac{\partial V}{\partial S}, \quad \Gamma = \frac{\partial^2 V}{\partial S^2}, \quad \Theta = \frac{\partial V}{\partial t}, \quad \nu = \frac{\partial V}{\partial \sigma}$$

**含义。** 期权价格对各类风险因子的敏感度：标的价格变动（Delta）、价格曲率（Gamma）、时间流逝（Theta）以及波动率变化（Vega）。

**实战如何赚钱。** 用于动态对冲风险。在基准示例中，Δ = N(d₁) = 0.64。
1. $N(d_1) = N(0.35) = 0.6368$
2. 标的股票每变动 1.00，一份看涨期权大约变动 0.64。
3. 若持有 1,000 份看涨期权多头，需要做空 $0.6368 \times 1000 = 637$ 股标的股票来做 Delta 对冲。

**面试考法。** 为什么临近到期时，平值期权（ATM）的 Gamma 最高？

<details><summary>查看答案</summary>

Gamma 度量的是 Delta 的变化速度：$\Gamma = \phi(d_1) / (S\sigma\sqrt{T})$。
在平值附近，$d_1 \approx 0$，正态密度函数 $\phi$ 达到峰值；同时随着剩余期限 T 缩小，分母中的 $\sqrt{T}$ 趋近于 0，导致 Gamma 急剧放大。临近到期时，平值期权的 Delta 会在极窄的价格区间内从接近 0 剧烈跳变到接近 1，因此 Delta 变化极快。而在深度实值或深度虚值区域，Delta 基本钉死在 1 或 0 附近，Gamma 接近于零。

</details>

**代码示例**
```python
from qtmath.level07_derivatives import delta, gamma, vega, theta

print(round(delta(100, 100, 0.05, 0.2, 1), 2))   # 0.64
print(round(gamma(100, 100, 0.05, 0.2, 1), 4))   # 0.0188
print(round(vega(100, 100, 0.05, 0.2, 1), 2))    # 37.52（波动率每变动 1.00）
print(round(theta(100, 100, 0.05, 0.2, 1), 2))   # -6.41（每年）
```

---

### 7.4 隐含波动率

$$\sigma_{\text{imp}} \text{ such that } \mathrm{BS}(\sigma_{\text{imp}}) = \text{market price}$$

**含义。** 市场报价中反推出来的预期波动率。它没有解析闭式解，需要通过数值方法反解。

**实战如何赚钱。** 对比隐含波动率与已实现波动率，寻找被高估或低估的期权。
1. 市场看涨期权报价为 10.45，反推得出隐含波动率为 20%。
2. 测算标的股票的已实现波动率，例如过去一个月为 15%。
3. 隐含波动率 20% 高于已实现波动率 15%，说明期权偏贵；反之若隐含低于已实现，则说明期权偏便宜。

**面试考法。** 什么是波动率微笑？它为什么会存在？

<details><summary>查看答案</summary>

如果 Black-Scholes 模型的假设完全成立，同一到期日不同行权价的期权应该拥有相同的隐含波动率。但真实市场并非如此：隐含波动率随行权价变化，呈现出“微笑”或“偏斜”形态（在股票市场中，通常低行权价的隐含波动率更高）。
原因在于：真实收益率存在肥尾和价格跳跃，且波动率会随价格变动（通常大跌时波动率飙升）。此外，投资者愿意为下行保护支付溢价，做市商也会对对冲成本高的尾部期权收取更高价格。深度虚值行权价上更高的隐含波动率，正是市场对 Black-Scholes 所忽略的尾部风险进行的定价。

</details>

**代码示例**
```python
from qtmath.level07_derivatives import implied_vol

iv = implied_vol(10.45, S=100, K=100, r=0.05, T=1)
print(round(iv, 3))   # 0.2
```

---

### 7.5 Gamma 损益

$$\text{P\&L} \approx \tfrac{1}{2}\ \Gamma\  S^2 \left(\sigma_{\text{realized}}^2 - \sigma_{\text{implied}}^2\right) dt$$

**含义。** 经过 Delta 对冲的期权多头，在已实现波动率高于隐含波动率时赚钱，低于隐含波动率时亏钱。

**实战如何赚钱。** 这是波动率交易的核心公式。以单日为例，设 Γ = 0.0188、S = 100、隐含波动率 20%、已实现波动率 30%、dt = 1/252：
1. $\tfrac{1}{2} \cdot 0.0188 \cdot 100^2 = 94.0$
2. $\sigma^2_{\text{realized}} - \sigma^2_{\text{implied}} = 0.09 - 0.04 = 0.05$
3. $94.0 \cdot 0.05 / 252 = 0.0186$（单日每份期权的损益；单日看似不多，但跨多日、多合约累积后相当可观）。

**面试考法。** 你持有正 Gamma（Long Gamma）头寸，结果市场横盘不动，会发生什么？

<details><summary>查看答案</summary>

你会亏钱。市场不动意味着已实现波动率接近 0，代入公式得到 $-\tfrac{1}{2}\Gamma S^2 \sigma_{\text{implied}}^2\  dt$。这恰好等于你每天支付的 Theta（时间衰减），而且因为价格没动，你没有任何低买高卖的再平衡收益。做多 Gamma 只有在标的波动幅度超过单日盈亏平衡点 $S \sigma_{\text{imp}} \sqrt{dt}$（本例中约为 1.26）时才能获利。

</details>

**代码示例**
```python
from qtmath.level07_derivatives import gamma, gamma_pnl, breakeven_move

g = gamma(100, 100, 0.05, 0.2, 1)
print(round(gamma_pnl(g, 100, 0.30, 0.20, 1 / 252), 4))   # 0.0186
print(round(breakeven_move(0.20, 100, 1 / 252), 2))       # 1.26
```

---

## 用 AI 练习

把下面这段提示词粘贴到 Grok Bot、ChatGPT、Claude 或 Gemini 中：

```text
你是我的量化导师。请就期权数学的 5 个核心公式逐一考我，每次只出一道题：
1）Black-Scholes 看涨期权定价，2）看涨-看跌平价关系，3）希腊字母（Delta、Gamma、Theta、Vega），
4）隐含波动率，5）Gamma 损益。
规则：每次只问 1 题并等我回答。尽量使用 S = K = 100、r = 5%、sigma = 20%、T = 1 这类具体数字。
等我作答后，告诉我是否正确，一步步展示推导和计算过程，再出下一题。
题目难度逐步递增。从公式 1 开始。
```

[上一关：第 6 关](../06-stochastic-calculus/README.md) · [首页](../../README.md) · [下一关：第 8 关](../08-portfolio-risk/README.md)
