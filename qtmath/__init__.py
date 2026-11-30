# free signals: https://194-242-56-10.sslip.io/m/gh
"""qtmath：量化交易机器人背后的数学库。

共 10 个关卡、50 个核心公式，每个公式都提供精简且经过完整测试的 Python 函数，
可直接集成到任意交易系统中。仅依赖 numpy 和 scipy。

    import qtmath as qm
    qm.kelly_fraction(p=0.55, b=1.0)        # 0.10
    qm.black_scholes_call(S=100, K=100, r=0.05, sigma=0.2, T=1)   # 10.45
    qm.sharpe_t_stat(0.2, 36)               # 1.2

每个关卡也同时以子模块形式导出：
probability, statistics, linear_algebra, optimization, time_series,
stochastic, derivatives, risk, microstructure, research。
"""

from . import level01_probability as probability
from . import level02_statistics as statistics
from . import level03_linear_algebra as linear_algebra
from . import level04_calculus_optimization as optimization
from . import level05_time_series as time_series
from . import level06_stochastic_calculus as stochastic
from . import level07_derivatives as derivatives
from . import level08_portfolio_risk as risk
from . import level09_microstructure as microstructure
from . import level10_research_ml as research

# 交易系统中最常用的顶层快捷函数。
from .level01_probability import bayes_posterior, poisson_pmf
from .level02_statistics import sharpe_t_stat, prob_at_least_one_false_win, ols_beta
from .level03_linear_algebra import portfolio_volatility, min_variance_weights, shrink_covariance
from .level04_calculus_optimization import mean_variance_weights, volatility_drag_growth
from .level05_time_series import log_returns, annualize_vol, half_life, garch_forecast
from .level06_stochastic_calculus import simulate_gbm, gamblers_ruin_win_probability
from .level07_derivatives import black_scholes_call, black_scholes_put, delta, gamma, vega, implied_vol
from .level08_portfolio_risk import (
    sharpe_ratio,
    annualize_sharpe,
    kelly_bet_fraction,
    parametric_var,
    parametric_es,
    max_drawdown,
)
from .level09_microstructure import spread_bps, book_imbalance, sqrt_impact, implementation_shortfall

kelly_fraction = kelly_bet_fraction
""":func:`kelly_bet_fraction` 的别名：f* = (b*p - q) / b。"""

__version__ = "1.0.0"
