[首页](../../README.md) · 第 5 关（共 10 关）

# 第 5 关 · 时间序列

*市场有时是有记忆的*

行业常用工具：statsmodels, arch

**适用人群：** 量化研究员、风险量化分析师。

---

### 5.1 对数收益率

$$
r_t = \ln\!\left(\frac{P_t}{P_{t-1}}\right), \qquad \sigma_{\text{yr}} = \sigma_{\text{day}}\sqrt{252}
$$

**含义。** 可以在时间维度上直接相加的收益率。

**实战如何赚钱。** 1% 的日波动率大约等于 15.9% 的年化波动率。这是把不同策略统一到同一年度标尺上的标准方法。

1. 日波动率：0.01。
2. 一年约有 252 个交易日，乘以 $\sqrt{252} \approx 15.8745$。
3. $0.01 \times 15.8745 = 0.1587$，即约 15.9%/年。

**面试考法。** 为什么用对数收益率，而不用简单收益率？

<details><summary>查看答案</summary>

对数收益率具有时间可加性：多日累计对数收益率就是每天对数收益率的直接求和，而简单收益率必须连乘。举个例子：先涨 10%，再跌回原点。对数收益率是 $+0.0953 - 0.0953 = 0$；简单收益率则是 $+10\%$ 和 $-9.09\%$，直接相加无法抵消。此外，对数收益率更接近对称分布，更便于按正态分布建模。对于微小涨跌幅，两者几乎相等。

</details>

**代码示例**

```python
from qtmath.level05_time_series import log_returns, annualize_vol

print(log_returns([100, 101]))   # [0.00995033]
print(annualize_vol(0.01))       # 0.15874507866387544
```

---

### 5.2 自相关

$$
\rho_k = \operatorname{Corr}(r_t,\  r_{t-k})
$$

**含义。** 今天的行情能不能透露明天的方向？

**实战如何赚钱。** 正自相关代表动量（趋势延续），负自相关代表均值回归。根据符号即可选择对应的策略类型。

1. 计算收益率的 1 阶滞后自相关系数。
2. 若 $\rho_1 > 0$，走势倾向于延续，顺势跟随（趋势/动量）。
3. 若 $\rho_1 < 0$，走势倾向于反转，逆势做回归（fade）。

**面试考法。** 1 阶滞后自相关系数为负意味着什么？

<details><summary>查看答案</summary>

上涨的日子之后往往跟着下跌的日子，反之亦然，即在日度尺度上呈现均值回归特征，适合做逆势反转策略。在极短时间尺度上，买卖价差跳动（bid-ask bounce）也会造成负自相关。例如序列 $+1, -1, +1, -1, +1, -1$ 的 $\rho_1 = -0.83$。但必须考虑交易成本：微弱的负自相关扣完手续费和滑点后可能荡然无存。

</details>

**代码示例**

```python
from qtmath.level05_time_series import autocorrelation

x = [1, -1, 1, -1, 1, -1]
print(autocorrelation(x, 1))     # -0.8333333333333334
```

---

### 5.3 平稳性（ADF 检验）

$$
\Delta y_t = \alpha + \gamma\  y_{t-1} + \sum_{i=1}^{p} \phi_i\  \Delta y_{t-i} + \varepsilon_t
$$

**含义。** 若能拒绝 $\gamma = 0$，说明序列会不断向其均值回归。

**实战如何赚钱。** 只有平稳的价差序列才能做均值回归交易。先检验，再交易。

1. 将差分 $\Delta y_t$ 对滞后一期水平值 $y_{t-1}$ 做回归。
2. 计算 $\gamma$ 的 t 统计量。
3. 含常数项时，5% 显著性水平下的临界值约为 $-2.86$。
4. 若统计量小于 $-2.86$，拒绝存在单位根的原假设，判定该序列平稳。

**面试考法。** 价格序列平稳吗？不平稳；收益率序列大致平稳。

<details><summary>查看答案</summary>

不平稳。价格像随机游走一样四处漂移：其均值和方差随时间变化，ADF 检验无法拒绝单位根。而收益率（对数价格的一阶差分）具有稳定的均值和方差，检验会拒绝单位根。正因如此，建模通常基于收益率；而做“价格回归均值”的交易时，必须先构造出能通过平稳性检验的价差序列。

</details>

**代码示例**

```python
import numpy as np
from qtmath.level05_time_series import adf_test

rng = np.random.default_rng(42)
returns = rng.normal(0, 0.01, 1000)
prices = 100 * np.exp(np.cumsum(returns))
print(adf_test(prices)["stationary_5pct"])    # False
print(adf_test(returns)["stationary_5pct"])   # True
```

---

### 5.4 协整与半衰期

$$
s_t = \ln A_t - \beta \ln B_t, \qquad t_{1/2} = -\frac{\ln 2}{\lambda}
$$

**含义。** 两个价格序列被长期绑定在一起，以及它们之间偏离收敛的速度有多快。

**实战如何赚钱。** 配对交易（Pairs trading）。当 $\lambda = -0.05$ 时，半衰期为 13.9 天。

1. 价差服从 $\Delta s_t = \lambda\  s_{t-1} + c + \varepsilon_t$。
2. $\lambda = -0.05$ 表示每天大约收敛 5% 的偏离。
3. 半衰期 $= -\ln 2 / \lambda = 0.6931 / 0.05 = 13.86$，约 13.9 天。
4. 用半衰期决定持仓周期：14 天半衰期的价差绝不是一笔日内或隔夜交易。

**面试考法。** 相关性与协整有什么区别？

<details><summary>查看答案</summary>

相关性衡量的是两个收益率序列每天是否同向波动；协整衡量的是两个价格水平是否被长期拴在一起——它们的某种线性组合（价差）是平稳的，偏离后会反复回归。两只股票可以日收益率高度相关，但价格长期越走越远；另两只股票日相关性不高，却可能存在协整关系。配对交易需要的是协整，因为只有协整才给价差收敛提供了回归依据。

</details>

**代码示例**

```python
from qtmath.level05_time_series import half_life

print(half_life(-0.05))          # 13.862943611198904
```

---

### 5.5 GARCH(1,1)

$$
\sigma_t^2 = \omega + \alpha\  \varepsilon_{t-1}^2 + \beta\  \sigma_{t-1}^2, \qquad \bar\sigma^2 = \frac{\omega}{1 - \alpha - \beta}
$$

**含义。** 波动率聚集：平静之后往往还是平静，风暴之后往往伴随风暴。

**实战如何赚钱。** 预测波动率以动态调整仓位。长期均衡方差 $= \omega / (1 - \alpha - \beta)$。

1. 取 $\omega = 0.00001$，$\alpha = 0.08$，$\beta = 0.9$。
2. $\alpha + \beta = 0.98 < 1$，因此该过程是平稳收敛的。
3. 长期方差 $= 0.00001 / 0.02 = 0.0005$。
4. 长期日波动率 $= \sqrt{0.0005} \approx 2.24\%$。
5. 当今日预测波动率高于该长期水平时，主动缩减仓位。

**面试考法。** 为什么金融市场会出现波动率聚集现象？

<details><summary>查看答案</summary>

消息与恐慌往往成群结队到来，市场参与者之间还会彼此触发连锁反应：一次大波动会引爆止损单、保证金追缴（margin call）和动态对冲，进而引发更多剧烈波动。市场消化重大信息需要好几天，而不是瞬间完成，因此今天的大冲击会抬高明天大幅波动的预期。GARCH 正是刻画了这一机制：$\alpha \varepsilon^2$ 项在冲击后立刻推高方差，而 $\beta$ 项让高波动缓慢衰减。收益率的方向依然极难预测，但波动的幅度却具有可预测性。

</details>

**代码示例**

```python
from qtmath.level05_time_series import garch_long_run_variance, garch_next_variance

print(garch_long_run_variance(0.00001, 0.08, 0.9))        # 0.0005 (0.00049999...)
print(garch_next_variance(0.00001, 0.08, 0.9, 0.03, 0.0005))  # 0.000532
```

---

## 借助 AI 练习

将以下提示词复制到 Grok Bot、ChatGPT、Claude 或 Gemini 中：

```text
请逐个公式对我进行量化交易中 5 个时间序列公式的测验：
1. 对数收益率与年化波动率（sigma_day * sqrt(252)）
2. 自相关（动量 vs 均值回归）
3. 平稳性与 ADF 检验
4. 协整、价差与半衰期（-ln 2 / lambda）
5. GARCH(1,1) 与长期方差 omega / (1 - alpha - beta)
规则：每次只问 1 题，等我作答后判断对错，展示正确计算或推导过程，
再问下一题。将数值计算题与面试概念题混合出题，从第 1 个公式开始。
最后按满分 5 分打分，并告诉我需要复习哪个公式。
```

---

[上一关：第 4 关](../04-calculus-optimization/README.md) · [下一关：第 6 关](../06-stochastic-calculus/README.md)
