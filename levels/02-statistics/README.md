[首页](../../README.md) · 第 2 关（共 10 关）

# 第 2 关 · 统计学

*是真的规律，还是噪音？*

行业常用工具：statsmodels, scipy

**适用人群：** 量化研究员、风险量化分析师。

代码：[`qtmath/level02_statistics.py`](../../qtmath/level02_statistics.py) · 测试：[`tests/test_level02.py`](../../tests/test_level02.py)

---

### 2.1 标准误

$$
SE = \frac{\sigma}{\sqrt{n}}
$$

**含义。** 衡量一个平均值的估计有多不确定。

**实战如何赚钱。** 帮你判断策略的平均单笔收益是不是真的大于零。

计算示例：一个交易机器人平均每笔赚 0.2%，单笔收益的标准差为 2%。交易 100 笔后：

1. $SE = 0.02 / \sqrt{100}$
2. $SE = 0.02 / 10 = 0.002$，即 0.2%。
3. 均值（0.2%）距离零仅有 1 个标准误，目前还不足以令人信服。

**面试考法。** 要把标准误减半，需要多少倍的数据量？

<details><summary>查看答案</summary>

需要 4 倍数据。因为 $SE \propto 1/\sqrt{n}$，要得到 $SE/2$ 就需要 $\sqrt{n'} = 2\sqrt{n}$，即 $n' = 4n$。当 $\sigma = 0.02$ 时：$n = 100$ 得到 0.002，$n = 400$ 得到 0.001。

</details>

**代码示例**

```python
from qtmath.level02_statistics import standard_error

print(standard_error(0.02, 100))  # 0.002
print(standard_error(0.02, 400))  # 0.001（4 倍数据，误差减半）
```

### 2.2 夏普比率的 t 统计量

$$
t \approx SR \times \sqrt{T}
$$

**含义。** 收益率序列的信噪比。注意 SR 和 T 必须采用相同的时间周期单位。

**实战如何赚钱。** 36 个月里月度夏普比率 SR 为 0.2，对应 t = 1.2，在统计上并不显著。

计算示例：

1. $\sqrt{36} = 6$
2. $t = 0.2 \times 6 = 1.2$
3. 常用门槛是 $|t| > 2$，因此 1.2 还不够。

**面试考法。** 4 年的年化夏普比率为 1，t 统计量是多少？

<details><summary>查看答案</summary>

$t = 1 \times \sqrt{4} = 2$。刚刚卡在常用门槛上，还算不上强有力的证据。若年化夏普比率只有 0.5，要达到 $t = 2$ 则需要 $T = (2/0.5)^2 = 16$ 年。

</details>

**代码示例**

```python
from qtmath.level02_statistics import sharpe_t_stat

print(sharpe_t_stat(0.2, 36))  # 1.2
print(sharpe_t_stat(1.0, 4))   # 2.0
```

### 2.3 普通最小二乘回归（OLS）

$$
\beta = (X^{\top} X)^{-1} X^{\top} y
$$

在一元回归中，公式简化为 $\beta = \dfrac{\mathrm{Cov}(x, y)}{\mathrm{Var}(x)}$。

**含义。** 最佳拟合的线性权重。

**实战如何赚钱。** 用于计算对冲比例、因子暴露以及信号权重。

计算示例：给定 $x = [1,2,3,4,5]$ 和 $y = [2,4,5,4,5]$：

1. 均值：$\bar{x} = 3$，$\bar{y} = 4$。
2. $\sum (x - \bar{x})(y - \bar{y}) = 6$。
3. $\sum (x - \bar{x})^2 = 10$。
4. $\beta = 6 / 10 = 0.6$。要对冲 1 单位的 $y$，需要配置 0.6 单位的 $x$。

**面试考法。** 从零推导一元回归的 $\beta$ 公式。

<details><summary>查看答案</summary>

最小化平方误差 $S(a, b) = \sum (y_i - a - b x_i)^2$。

1. 令 $\partial S / \partial a = 0$，得 $a = \bar{y} - b \bar{x}$。
2. 令 $\partial S / \partial b = 0$，得 $\sum x_i (y_i - a - b x_i) = 0$。
3. 代入 $a$，化简得 $\sum (x_i - \bar{x})(y_i - \bar{y}) = b \sum (x_i - \bar{x})^2$。
4. 因此 $b = \mathrm{Cov}(x, y) / \mathrm{Var}(x)$。

</details>

**代码示例**

```python
from qtmath.level02_statistics import ols_beta_one_variable

x = [1, 2, 3, 4, 5]
y = [2, 4, 5, 4, 5]
print(round(ols_beta_one_variable(x, y), 2))  # 0.6
```

### 2.4 相关系数与 R²

$$
\rho = \frac{\mathrm{Cov}(X, Y)}{\sigma_X \  \sigma_Y}
\qquad
R^2 = 1 - \frac{SS_{res}}{SS_{tot}}
$$

**含义。** 衡量两个序列联动有多紧密，以及模型解释了多少方差。

**实战如何赚钱。** 在金融市场中，极小的 R² 也可能是真实且可交易的统计优势（edge）。

计算示例：一个信号能解释日收益率 1% 的方差，即 $R^2 = 0.01$、$\rho = 0.1$。表面看很弱，但如果它是真实存在的，并在大量交易中持续重复，依然可以构成微小而稳定的盈利优势。要用标准误（2.1）来检验，而不是靠肉眼拍脑袋判断。

**面试考法。** X 关于 0 对称，Corr(X, X²) 是多少？它们相互独立吗？

<details><summary>查看答案</summary>

Corr(X, X²) = 0，但它们并不独立。

1. $\mathrm{Cov}(X, X^2) = E[X^3] - E[X]\ E[X^2]$。
2. X 关于 0 对称，因此 $E[X] = 0$ 且 $E[X^3] = 0$。
3. 所以协方差为 0，相关系数也为 0。
4. 但只要知道 X，就能完全确定 X²。相关系数只能捕捉线性关系。

</details>

**代码示例**

```python
import numpy as np
from qtmath.level02_statistics import correlation

x = np.array([-2, -1, 0, 1, 2.0])
print(correlation(x, x**2))  # 0.0
```

### 2.5 多重检验

$$
P(\geq 1 \text{ false win}) = 1 - (1 - \alpha)^{N}
$$

**含义。** 尝试的想法足够多，总有一些会靠运气过关。

**实战如何赚钱。** 在 5% 显著性水平下做 20 次检验，至少出现 1 个虚假优胜策略的概率高达 64%。懂得这一点，能避免你去实盘交易一个“碰巧走运”的回测。

计算示例：

1. 单次检验不出现误报的概率：$1 - 0.05 = 0.95$。
2. 全部 20 次检验都无误报的概率：$0.95^{20} \approx 0.358$。
3. 至少出现 1 个虚假优胜者的概率：$1 - 0.358 = 0.642$，约 64%。

**面试考法。** 为什么你跑出来最好的回测结果往往被高估了？

<details><summary>查看答案</summary>

因为你是从一大堆策略里专门挑出表现最好的那一个。即使所有想法本身都毫无价值，N 个带噪音结果里的最大值也会天然向上偏。在 5% 水平下做 20 次检验，期望就会出现 $20 \times 0.05 = 1$ 个虚假优胜者。解决办法：完整记录自己做过的每一次检验；提高显著性门槛，如使用 Bonferroni 校正（$\alpha / N$，此处为 0.25%）；并在搜索过程从未碰过的样本外数据上做验证。

</details>

**代码示例**

```python
from qtmath.level02_statistics import prob_at_least_one_false_win

print(round(prob_at_least_one_false_win(20, 0.05), 2))  # 0.64
```

---

## 借助 AI 练习

将以下提示词复制到 Grok Bot、ChatGPT、Claude 或 Gemini 中：

```text
你是量化面试教练。请按顺序逐个公式对我进行以下 5 个统计学公式的测验：
2.1 标准误：SE = sigma / sqrt(n)
2.2 夏普比率的 t 统计量：t ~ SR * sqrt(T)
2.3 OLS 回归：beta = (X'X)^-1 X'y，以及一元形式 beta = Cov(x,y)/Var(x)
2.4 相关系数与 R^2
2.5 多重检验：1 - (1 - alpha)^N
规则：每次只问一题，等我回答后再判断对错，一步步展示推导或计算过程，
然后再问下一题。先从简单的数值计算题开始，再过渡到更难的“为什么”原理题。
最后按满分 5 分打分，并告诉我哪些公式需要复习。请用通俗易懂的语言。
```

[上一关：第 1 关](../01-probability/README.md) · [首页](../../README.md) · [下一关：第 3 关](../03-linear-algebra/README.md)
