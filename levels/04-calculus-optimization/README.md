[首页](../../README.md) · 第 4 关（共 10 关）

# 第 4 关 · 微积分与最优化

*寻找最优决策*

行业常用工具：scipy.optimize, cvxpy

**适用人群：** 路线图将各岗位标注在第 1 至 3、5、7 至 10 关（量化研究员、量化开发工程师、量化交易员、风险量化分析师），而第 4 关是所有这些岗位共同的底层工具箱：每一次参数拟合、每一个投资组合构建、每一个模型训练，本质上都是最优化问题。

代码位于 [`qtmath/level04_calculus_optimization.py`](../../qtmath/level04_calculus_optimization.py)。运行测试：`python -m pytest tests/test_level04.py -q`。

---

### 4.1 泰勒展开

$$f(x+h) \approx f(x) + f'(x)\ h + \tfrac{1}{2} f''(x)\ h^2$$

**含义。** 用多项式在某一点附近近似任意光滑函数。

**实战如何赚钱。** 期权盈亏（P&L）近似等于 Δ·dS + ½Γ·dS² + Θ·dt。计算示例：设 Δ = 0.5，Γ = 0.1，Θ = -0.02/天，标的变动 dS = 2 且过了一天：
1. Delta 项：0.5 × 2 = 1.0
2. Gamma 项：½ × 0.1 × 2² = 0.2
3. Theta 项：-0.02 × 1 = -0.02
4. 合计：1.0 + 0.2 - 0.02 = 1.18

**面试考法。** 心算估计 √101。

<details><summary>查看答案</summary>

约 10.05。取 f(x) = √x，在 x = 100 处展开。此时 f = 10，f′ = 1/(2·10) = 0.05，h = 1。
f(101) ≈ 10 + 0.05 × 1 = 10.05。加上二阶项 ½ × (-1/4000) × 1 = -0.000125，得 10.049875。真实值为 10.0498756。
</details>

**代码示例**
```python
from qtmath.level04_calculus_optimization import sqrt_taylor, option_pnl_taylor

print(round(sqrt_taylor(101, 10), 2))              # 10.05
print(option_pnl_taylor(0.5, 0.1, -0.02, 2.0, 1))  # 1.18
```

### 4.2 梯度下降

$$\theta \leftarrow \theta - \eta\ \nabla L(\theta)$$

**含义。** 沿着误差下降的方向一步步往下走，不断迭代。

**实战如何赚钱。** 所有机器学习模型都是这样训练出来的。再好的信号模型，前提也是拟合过程能真正收敛。计算示例：设 L = θ²，则 ∇L = 2θ。取 η = 0.1，每一步都会把 θ 乘以 1 - 0.1 × 2 = 0.8。从 1 出发：0.8、0.64、0.512……逐步逼近 0。

**面试考法。** 如果学习率 η 设得太大，会发生什么？

<details><summary>查看答案</summary>

会发散。对于 L = θ²，每步都会把 θ 乘以 (1 - 2η)。当 η = 1.5 时，乘数是 -2，于是 θ 依次变成 1、-2、4、-8、16、-32：每次都越过最小值，且离目标越来越远。只有当 |1 - 2η| < 1（即 0 < η < 1）时才会收敛。一般而言，收敛上限为 η < 2 / 曲率。
</details>

**代码示例**
```python
from qtmath.level04_calculus_optimization import gradient_descent, gd_converges

grad = lambda t: 2 * t                               # L = theta^2
print(gradient_descent(grad, [1.0], 1.5, 5))         # [-32.]（发散）
print(gd_converges(1.5, 2.0), gd_converges(0.1, 2.0))  # False True
```

### 4.3 拉格朗日乘数法

$$\nabla f = \lambda\ \nabla g$$

**含义。** 在满足约束条件的前提下求最优解。

**实战如何赚钱。** 在固定风险或预算约束下追求最大收益。计算示例：在 x + y = 10 的约束下最大化 xy。
1. 设 f = xy，g = x + y，则 ∇f = (y, x)，∇g = (1, 1)。
2. 由 ∇f = λ∇g 得 y = λ 且 x = λ，因此 x = y。
3. 代入约束：2x = 10，得 x = y = 5。
4. 最大值：5 × 5 = 25。

**面试考法。** 在 x + y = 10 的条件下，最大化 xy。

<details><summary>查看答案</summary>

最大值为 25，在 x = y = 5 处取得。直接代入法结果相同：xy = x(10 - x)，求导得 10 - 2x = 0，解得 x = 5。
</details>

**代码示例**
```python
from qtmath.level04_calculus_optimization import lagrange_max_product

x, y, best = lagrange_max_product(10)
print(x, y, best)   # 5.0 5.0 25.0
```

### 4.4 均值-方差最优权重

$$w^* = \frac{1}{\gamma}\ \Sigma^{-1}\mu$$

**含义。** 权重随预期收益增大而提高，随风险增大而降低（马科维茨组合理论）。

**实战如何赚钱。** 它是现代投资组合构建的基石。计算示例：单一资产，预期收益 μ = 10%，波动率 20%（方差 0.04），风险厌恶系数 γ = 2：
1. w = (1/2) × (1/0.04) × 0.10
2. w = 0.5 × 25 × 0.10 = 1.25

μ 越高权重越大，方差越高权重越小。`mean_variance_weights_budget` 借助拉格朗日乘数加入了“权重之和等于 1”的预算约束。

**面试考法。** 为什么均值-方差优化器会疯狂放大估计误差？

<details><summary>查看答案</summary>

因为它把预期收益估计值 μ 乘上了 Σ⁻¹。当两个资产高度相关时，Σ⁻¹ 中的元素会非常大，导致 μ 的极微小变动演变成权重的剧烈跳动。举个例子：两个波动率 20%、相关系数 0.99、μ 均为 10% 的资产，各自最优权重约为 1.26；只要把其中一个的 μ 改成 10.1%，权重就会瞬间变成约 0.01 和 2.51。优化器会把 μ 里的噪音当成真正的阿尔法（edge）重仓押注。解决办法：收缩估计、加入权重约束、引入先验分布。
</details>

**代码示例**
```python
import numpy as np
from qtmath.level04_calculus_optimization import mean_variance_weights

print(mean_variance_weights([0.10], [[0.04]], gamma=2))   # [1.25]
cov = np.array([[0.04, 0.0396], [0.0396, 0.04]])
print(mean_variance_weights([0.10, 0.101], cov).round(2))  # [0.01 2.51]
```

### 4.5 凸性与琴生不等式（Jensen）

$$E[f(X)] \ge f(E[X]) \quad \text{for convex } f$$

**含义。** 弯曲函数的平均值，不等于平均值的函数值。

**实战如何赚钱。** 波动率拖累（volatility drag）：复利增长率 ≈ 算术均值 - σ²/2。若均值收益 10%、波动率 20%，实际复利增速约为 0.10 - 0.20²/2 = 0.10 - 0.02 = 0.08，即约 8%。策略的算术平均收益率会高估你账户真实的复利增长。

**面试考法。** 先涨 50%，再跌 50%，现在盈亏如何？

<details><summary>查看答案</summary>

亏损 25%。1.5 × 0.5 = 0.75。两期算术平均收益率是 0%，但复利结果是 -25%。
</details>

**代码示例**
```python
from qtmath.level04_calculus_optimization import volatility_drag_growth, round_trip_return

print(round(volatility_drag_growth(0.10, 0.20), 2))  # 0.08
print(round(round_trip_return(0.5, -0.5), 2))        # -0.25
```

---

## 借助 AI 练习

将以下提示词复制到 Grok Bot、ChatGPT、Claude 或 Gemini 中：

```text
你是量化面试官。请逐个公式对我进行以下 5 个公式的测验：
1. 泰勒展开（心算估计 sqrt(101)；用 delta、gamma、theta 估算期权盈亏）
2. 梯度下降（学习率太大会怎样）
3. 拉格朗日乘数法（在 x + y = 10 约束下最大化 xy）
4. 均值-方差权重 w = (1/gamma) * inverse(Sigma) * mu（为什么会放大估计误差）
5. 凸性与琴生不等式（波动率拖累；先涨 50% 再跌 50%）
每次只问一题，等我作答后判断对错，一步步展示推导或计算过程，
再出一道更难的追问题。只有在我说“下一题”时再进入下一个公式。请用大白话讲解。
```

[上一关：第 3 关](../03-linear-algebra/README.md) · [下一关：第 5 关](../05-time-series/README.md)
