[首页](../../README.md) · 第 6 关（共 10 关）

# 第 6 关 · 随机微积分

*随机路径的数学*

行业常用工具：numpy（蒙特卡洛模拟）

**适用人群：** 岗位对照表里没有任何岗位只依赖这一关，但每个岗位都离不开它。量化开发工程师基于它构建蒙特卡洛引擎，量化交易员每天都要看由它算出的期权与风险指标，风险量化分析师每天都在用时间平方根法则，量化研究员则在它之上搭建各类模型。

代码：[`qtmath/level06_stochastic_calculus.py`](../../qtmath/level06_stochastic_calculus.py) · 测试：[`tests/test_level06.py`](../../tests/test_level06.py)

---

### 6.1 随机游走

$$S_t = S_0 + \sum_{i=1}^{t} X_i, \qquad \operatorname{Var}(S_t - S_0) = t\ \sigma^2$$

**含义。** 偏离起点的距离按时间的平方根增长，而不是按时间线性增长。

**实战如何赚钱。** 它解释了为什么风险随持有期的平方根缩放。
计算示例：每一步的方差为 1（取 +1 或 -1）。走 100 步后，总方差为 100。典型偏离距离是方差的平方根：sqrt(100) = 10。要想让典型距离翻倍，需要走 4 倍的步数。同样的法则也用于把日波动率换算为年化波动率：乘以 sqrt(252)，而不是乘以 252。

**面试考法。** 公平的 ±1 随机游走 100 步后，距离起点的典型距离是多少？

<details><summary>查看答案</summary>

每一步的均值为 0、方差为 1。由于各步相互独立，方差可以直接相加：Var = 100 · 1 = 100。标准差 = sqrt(100) = **10**。

</details>

**代码示例**

```python
from qtmath.level06_stochastic_calculus import random_walk_typical_distance

print(random_walk_typical_distance(100))  # 10.0
```

---

### 6.2 布朗运动

$$W_t \sim \mathcal{N}(0,\ t), \qquad (dW)^2 = dt$$

**含义。** 具有独立增量的连续时间随机游走。

**实战如何赚钱。** 它是几乎所有连续时间价格模型的基础构件。
计算示例：把一年切分为 250 步，因此 dt = 1/250。每一步增量 dW 服从方差为 dt 的正态分布。250 步之和的方差为 250 · (1/250) = 1，所以 W_1 ~ N(0, 1)。蒙特卡洛定价引擎中的每一条价格路径，都是由这些微小步长拼接而成的。

**面试考法。** 为什么 (dW)² = dt 而不是 0？

<details><summary>查看答案</summary>

dW 的方差为 dt，因此 (dW)² 的均值为 dt。它的方差为 2·dt²，远远小于 dt。把 n 个平方步长加起来：总和的均值是 n · dt = t，而离散程度缩小到 2t²/n。因此平方和收敛到 t。它不为 0 是因为布朗路径非常“粗糙”：步长量级是 sqrt(dt)，而不是 dt。光滑路径的步长量级才是 dt，其平方和才会趋近于 0。这正是布朗路径在微积分中需要多出一项的原因。

</details>

**代码示例**

```python
from qtmath.level06_stochastic_calculus import simulate_brownian_motion, quadratic_variation

w = simulate_brownian_motion(n_steps=100_000, t=1.0, seed=3)[0]
print(round(quadratic_variation(w), 1))  # 1.0（(dW)^2 之和约等于 t）
```

---

### 6.3 几何布朗运动

$$dS = \mu S\ dt + \sigma S\ dW \quad\Longrightarrow\quad S_t = S_0 \exp\!\Big(\big(\mu - \tfrac{\sigma^2}{2}\big)t + \sigma W_t\Big)$$

**含义。** 方程的解为 S_t = S_0 · exp((μ - σ²/2)t + σW_t)。真正随机的是收益率，而不是价格的绝对变动。

**实战如何赚钱。** 它是标准的股票价格模型，也是蒙特卡洛定价的核心引擎。
计算示例：设 S_0 = 100，μ = 10%，σ = 20%，t = 1，取典型冲击 W = 0。指数部分为 (0.10 - 0.02) · 1 = 0.08，因此 S_1 = 100 · e^0.08 = 108.33。而平均价格为 100 · e^0.10 = 110.52，高于典型（中位数）价格，因为相同对数幅度下，上涨带来的绝对收益大于下跌带来的绝对亏损。

**面试考法。** 为什么几何布朗运动（GBM）的价格永远不会变成负数？

<details><summary>查看答案</summary>

价格等于 S_0 乘以一个指数函数，而任意实数的指数恒为正数。因此只要 S_0 > 0，无论 W_t 取何值，都有 S_t > 0。另一个角度看：随机冲击是乘性的（σS dW）。当 S 接近 0 时，价格波动幅度也会随之趋近于 0，因此路径不可能穿过零点。

</details>

**代码示例**

```python
from qtmath.level06_stochastic_calculus import gbm_terminal_price, gbm_expected_price

print(round(float(gbm_terminal_price(100, 0.10, 0.20, 1.0, 0.0)), 2))  # 108.33
print(round(gbm_expected_price(100, 0.10, 1.0), 2))                    # 110.52
```

---

### 6.4 伊藤引理

$$df = \Big(f_t + \mu f_x + \tfrac{1}{2}\sigma^2 f_{xx}\Big)\ dt + \sigma f_x\ dW$$

**含义。** 随机过程版本的链式法则，多出了一个 ½σ² 二阶项。

**实战如何赚钱。** 它是推导 Black-Scholes 公式的工具，也解释了波动率拖累（volatility drag）的来源。
计算示例：设 μ = 10%，σ = 20%：对数价格的漂移项为 μ - σ²/2 = 0.10 - 0.02 = 0.08。这 2% 的差额就是波动率拖累。一只平均年化算术收益为 10% 的股票，按复利计算实际年化增速大约只有 8%。

**面试考法。** 对 f = ln S 应用伊藤引理。

<details><summary>查看答案</summary>

对于 dS = μS dt + σS dW：f_t = 0，f_x = 1/S，f_xx = -1/S²。
漂移项：0 + μS · (1/S) + ½σ²S² · (-1/S²) = μ - σ²/2。
扩散项：σS · (1/S) = σ。
因此 d(ln S) = (μ - σ²/2) dt + σ dW。两边积分即可得到 6.3 节中的 GBM 闭式解。

</details>

**代码示例**

```python
from qtmath.level06_stochastic_calculus import ito_log_drift, volatility_drag

print(round(ito_log_drift(0.10, 0.20), 4))  # 0.08
print(round(volatility_drag(0.20), 4))      # 0.02
```

---

### 6.5 鞅与赌徒破产

$$E[X_{t+1} \mid \text{now}] = X_t, \qquad P(\text{win}) = \frac{i}{N}$$

**含义。** 在公平博弈中，没有任何下注策略能创造正期望优势。

**实战如何赚钱。** 它划清了“纯靠运气”能做到和绝对做不到的边界。
计算示例：初始本金 30，赢到 100 或输光到 0 就停手，抛公平硬币，每次下注 1。你的期望财富在任何时刻都保持为 30。游戏结束时，你以概率 p 持有 100，以概率 1 - p 持有 0，因此 100p = 30，解得 p = 30/100 = 30%。

**面试考法。** 每次输了就把赌注翻倍（马丁格尔加倍法），能战胜公平博弈吗？

<details><summary>查看答案</summary>

不能。假设总本金为 1023，首次下注 1。你最多能扛住连续 10 次亏损（1+2+...+512 = 1023）。连续 10 次全输的概率为 (1/2)^10 = 1/1024，一旦发生就会亏光 1023；其余情况你都能净赢 1。期望收益为：(1023/1024) · 1 - (1/1024) · 1023 = 0。这种下注法只是改变了收益分布的形状：把结果变成大量小赚加上极少数巨亏。期望值依然是 0，因为公平赌局的线性组合仍然是鞅。

</details>

**代码示例**

```python
from qtmath.level06_stochastic_calculus import gamblers_ruin_win_probability, doubling_strategy_ruin_probability

print(gamblers_ruin_win_probability(30, 100))                  # 0.3
print(round(doubling_strategy_ruin_probability(1023), 6))      # 0.000977
```

---

## 用 AI 练习

把下面这段提示词粘贴到 Grok Bot、ChatGPT、Claude 或 Gemini 中：

```text
你是一名量化面试官。请就以下 5 个公式逐一考我，每次只出一道题：
1. 随机游走：Var = t * sigma^2（100 步公平 ±1 游走的典型距离为 10）。
2. 布朗运动：W_t ~ N(0, t) 且 (dW)^2 = dt。
3. 几何布朗运动：S_t = S_0 exp((mu - sigma^2/2) t + sigma W_t)。
4. 伊藤引理：df = (f_t + mu f_x + 0.5 sigma^2 f_xx) dt + sigma f_x dW。
5. 鞅与赌徒破产：本金 30，目标 100 或归零，P(赢) = 30%。
规则：每次只问 1 题，等我回答后，先判断对错，用通俗语言展示完整推导过程，
然后再进入下一个公式。先出数值计算题，再追问原理题（“为什么”）。
全部 5 题结束后，给我打分并指出我最需要复习的公式。
```

[← 上一关：第 5 关](../05-time-series/README.md) · [下一关：第 7 关 →](../07-derivatives/README.md)
