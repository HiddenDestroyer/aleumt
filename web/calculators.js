"use strict";

/**
 * 纯前端量化数学计算引擎（复刻 qtmath 31 个核心试算器）
 * 用于 GitHub Pages / 纯静态托管环境，无需后端即可实时精准计算。
 */
(function (global) {
  const SQRT_2PI = Math.sqrt(2 * Math.PI);
  const EULER_GAMMA = 0.5772156649015329;

  function erf(x) {
    const sign = x < 0 ? -1 : 1;
    const ax = Math.abs(x);
    const t = 1 / (1 + 0.3275911 * ax);
    const y =
      1 -
      (((((1.061405429 * t - 1.453152027) * t + 1.421413741) * t - 0.284496736) * t + 0.254829592) *
        t) *
        Math.exp(-ax * ax);
    return sign * y;
  }

  function normPdf(x) {
    return Math.exp(-0.5 * x * x) / SQRT_2PI;
  }

  function normCdf(x) {
    return 0.5 * (1 + erf(x / Math.SQRT2));
  }

  // Acklam 近似逆标准正态分布（精度 ~1e-9）
  function normPpf(p) {
    if (!(p > 0 && p < 1)) throw new Error("置信水平/概率必须在 (0, 1) 之间");
    const a = [
      -3.969683028665376e1, 2.209460984245205e2, -2.759285104469687e2,
      1.38357751867269e2, -3.066479806614716e1, 2.506628277459239,
    ];
    const b = [
      -5.447609879822406e1, 1.615858368580409e2, -1.556989798598866e2,
      6.680131188771972e1, -1.328068155288572e1,
    ];
    const c = [
      -7.784894002430293e-3, -3.223964580411365e-1, -2.400758277161838,
      -2.549732539343734, 4.374664141464968, 2.938163982698783,
    ];
    const d = [
      7.784695709041462e-3, 3.224671290700398e-1, 2.445134137142996, 3.754408661907416,
    ];
    const plow = 0.02425;
    const phigh = 1 - plow;
    let q, r;
    if (p < plow) {
      q = Math.sqrt(-2 * Math.log(p));
      return (((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) /
        ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1);
    }
    if (p <= phigh) {
      q = p - 0.5;
      r = q * q;
      return (((((a[0] * r + a[1]) * r + a[2]) * r + a[3]) * r + a[4]) * r + a[5]) * q /
        (((((b[0] * r + b[1]) * r + b[2]) * r + b[3]) * r + b[4]) * r + 1);
    }
    q = Math.sqrt(-2 * Math.log(1 - p));
    return -(((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) /
      ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1);
  }

  function bsCall(S, K, r, sigma, T) {
    const sqrtT = Math.sqrt(T);
    const d1 = (Math.log(S / K) + (r + 0.5 * sigma * sigma) * T) / (sigma * sqrtT);
    const d2 = d1 - sigma * sqrtT;
    return S * normCdf(d1) - K * Math.exp(-r * T) * normCdf(d2);
  }

  function bsPut(S, K, r, sigma, T) {
    const sqrtT = Math.sqrt(T);
    const d1 = (Math.log(S / K) + (r + 0.5 * sigma * sigma) * T) / (sigma * sqrtT);
    const d2 = d1 - sigma * sqrtT;
    return K * Math.exp(-r * T) * normCdf(-d2) - S * normCdf(-d1);
  }

  function impliedVolCall(price, S, K, r, T) {
    const discK = K * Math.exp(-r * T);
    const lower = Math.max(0, S - discK);
    if (price < lower - 1e-9 || price >= S) {
      throw new Error(`期权价格超出无套利区间 [${lower.toFixed(4)}, ${S.toFixed(4)})`);
    }
    let lo = 1e-6;
    let hi = 5.0;
    for (let iter = 0; iter < 100; iter++) {
      const mid = 0.5 * (lo + hi);
      const val = bsCall(S, K, r, mid, T);
      if (Math.abs(val - price) < 1e-10) return mid;
      if (val > price) hi = mid;
      else lo = mid;
    }
    return 0.5 * (lo + hi);
  }

  function poissonPmf(k, lam) {
    if (k < 0 || !Number.isInteger(k)) throw new Error("到达次数 k 必须是非负整数");
    if (!(lam > 0)) throw new Error("到达率 λ 必须大于 0");
    let logFact = 0;
    for (let i = 2; i <= k; i++) logFact += Math.log(i);
    return Math.exp(k * Math.log(lam) - lam - logFact);
  }

  function checkProb(x, name) {
    if (!(x >= 0 && x <= 1)) throw new Error(`${name} 必须在 [0, 1] 范围内`);
  }

  function formatMoney(v) {
    return "$" + Math.round(v).toLocaleString("en-US");
  }

  function run(fid, params) {
    const f = (k) => {
      const v = Number(params[k]);
      if (!Number.isFinite(v)) throw new Error(`参数 ${k} 必须是有效数字`);
      return v;
    };
    const i = (k) => Math.round(f(k));

    if (fid === "1.1") {
      const prior = f("prior"), pa = f("p_pos_given_a"), pna = f("p_pos_given_not_a");
      checkProb(prior, "先验概率");
      checkProb(pa, "真阳性率");
      checkProb(pna, "假阳性率");
      const denom = pa * prior + pna * (1 - prior);
      if (denom <= 0) throw new Error("证据概率 P(+) 不能为 0");
      const val = (pa * prior) / denom;
      return {
        results: [{ label: "后验概率 P(A | +)", value: `${val.toFixed(4)} (${(val * 100).toFixed(2)}%)`, highlight: true }],
        call: `qm.probability.bayes_posterior(${prior}, ${pa}, ${pna})`,
      };
    }
    if (fid === "1.3") {
      const vx = f("var_x"), vy = f("var_y"), cov = f("cov_xy");
      if (vx < 0 || vy < 0) throw new Error("方差必须 >= 0");
      const maxCov = Math.sqrt(vx * vy);
      if (Math.abs(cov) > maxCov + 1e-12) throw new Error(`|Cov| 不能超过 √(Var(X)·Var(Y)) = ${maxCov.toFixed(4)}`);
      const v = Math.max(0, vx + vy + 2 * cov);
      return {
        results: [
          { label: "总方差 Var(X + Y)", value: v.toFixed(6), highlight: true },
          { label: "总标准差 Std(X + Y)", value: `${Math.sqrt(v).toFixed(4)} (${(Math.sqrt(v) * 100).toFixed(2)}%)` },
        ],
        call: `qm.probability.variance_of_sum(${vx}, ${vy}, ${cov})`,
      };
    }
    if (fid === "1.5") {
      const k = i("k"), lam = f("lam");
      const pmf = poissonPmf(k, lam);
      let cdf = 0;
      for (let j = 0; j <= k; j++) cdf += poissonPmf(j, lam);
      cdf = Math.min(1, cdf);
      return {
        results: [
          { label: `恰好到达 ${k} 次概率 P(X = k)`, value: `${pmf.toFixed(4)} (${(pmf * 100).toFixed(2)}%)`, highlight: true },
          { label: `最多到达 ${k} 次概率 P(X ≤ k)`, value: `${cdf.toFixed(4)} (${(cdf * 100).toFixed(2)}%)` },
        ],
        call: `qm.probability.poisson_pmf(${k}, ${lam})`,
      };
    }
    if (fid === "2.1") {
      const sigma = f("sigma"), n = i("n");
      if (sigma < 0 || n <= 0) throw new Error("σ 必须 >= 0 且 n 必须 > 0");
      const se = sigma / Math.sqrt(n);
      return {
        results: [
          { label: "均值标准误 SE", value: se.toFixed(4), highlight: true },
          { label: "95% 置信区间半宽 (±1.96 SE)", value: `±${(1.96 * se).toFixed(4)}` },
        ],
        call: `qm.statistics.standard_error(${sigma}, ${n})`,
      };
    }
    if (fid === "2.2") {
      const sr = f("sharpe"), T = f("periods");
      if (!(T > 0)) throw new Error("周期数 T 必须 > 0");
      const t = sr * Math.sqrt(T);
      const pv = 2 * (1 - normCdf(Math.abs(t)));
      const sig = pv < 0.05 ? "在 5% 水平显著" : "尚未达到 5% 统计显著";
      return {
        results: [
          { label: "t 统计量", value: t.toFixed(3), highlight: true },
          { label: "双侧 p 值", value: `${pv.toFixed(4)}（${sig}）` },
        ],
        call: `qm.statistics.sharpe_t_stat(${sr}, ${T})`,
      };
    }
    if (fid === "2.5") {
      const n = i("n_tests"), alpha = f("alpha");
      if (n < 1 || !(alpha > 0 && alpha < 1)) throw new Error("N 必须 >= 1 且 α 须在 (0, 1) 内");
      const pf = 1 - Math.pow(1 - alpha, n);
      const bonf = alpha / n;
      return {
        results: [
          { label: "至少出现 1 个伪胜者的概率", value: `${(pf * 100).toFixed(2)}%`, highlight: true },
          { label: "Bonferroni 校正后阈值 α'", value: `${bonf.toFixed(5)} (${(bonf * 100).toFixed(3)}%)` },
        ],
        call: `qm.statistics.prob_at_least_one_false_win(${n}, ${alpha})`,
      };
    }
    if (fid === "3.2") {
      const w1 = f("w1"), vol1 = f("vol1"), vol2 = f("vol2"), rho = f("rho");
      if (vol1 < 0 || vol2 < 0 || Math.abs(rho) > 1) throw new Error("波动率须 >= 0 且相关系数须在 [-1, 1]");
      const w2 = 1 - w1;
      const v = Math.max(0, w1 * w1 * vol1 * vol1 + w2 * w2 * vol2 * vol2 + 2 * w1 * w2 * rho * vol1 * vol2);
      const vol = Math.sqrt(v);
      return {
        results: [
          { label: "投资组合波动率 σ_p", value: `${(vol * 100).toFixed(2)}%`, highlight: true },
          { label: "组合方差 σ_p²", value: v.toFixed(6) },
        ],
        call: `qm.linear_algebra.two_asset_volatility(${w1}, ${vol1}, ${vol2}, ${rho})`,
      };
    }
    if (fid === "4.1") {
      const delta = f("delta"), gamma = f("gamma"), theta = f("theta"), ds = f("d_s"), dt = f("dt");
      const tD = delta * ds;
      const tG = 0.5 * gamma * ds * ds;
      const tT = theta * dt;
      const pnl = tD + tG + tT;
      const fmtS = (v, d = 3) => (v >= 0 ? "+" : "") + v.toFixed(d);
      return {
        results: [
          { label: "期权近似盈亏 ΔV", value: fmtS(pnl, 4), highlight: true },
          { label: "其中 Delta 项 / Gamma 项 / Theta 项", value: `${fmtS(tD)} / ${fmtS(tG)} / ${fmtS(tT)}` },
        ],
        call: `qm.optimization.option_pnl_taylor(${delta}, ${gamma}, ${theta}, ${ds}, ${dt})`,
      };
    }
    if (fid === "4.3") {
      const total = f("total");
      const x = total / 2;
      const prod = x * x;
      return {
        results: [
          { label: "最大乘积 x·y", value: prod.toFixed(4), highlight: true },
          { label: "最优解 (x*, y*)", value: `(${x.toFixed(4)}, ${x.toFixed(4)})` },
        ],
        call: `qm.optimization.lagrange_max_product(${total})`,
      };
    }
    if (fid === "4.5") {
      const mean = f("mean"), sigma = f("sigma");
      if (sigma < 0) throw new Error("波动率 σ 必须 >= 0");
      const drag = 0.5 * sigma * sigma;
      const g = mean - drag;
      return {
        results: [
          { label: "预期复合增长率 g ≈ μ - σ²/2", value: `${(g * 100).toFixed(2)}%`, highlight: true },
          { label: "波动率拖累 σ²/2", value: `-${(drag * 100).toFixed(2)}%` },
        ],
        call: `qm.optimization.volatility_drag_growth(${mean}, ${sigma})`,
      };
    }
    if (fid === "5.1") {
      const sd = f("sigma_daily"), p = i("periods");
      if (sd < 0 || p < 1) throw new Error("日波动率须 >= 0 且交易日数须 >= 1");
      const ann = sd * Math.sqrt(p);
      return {
        results: [{ label: "年化波动率 σ_yr", value: `${(ann * 100).toFixed(2)}%`, highlight: true }],
        call: `qm.time_series.annualize_vol(${sd}, ${p})`,
      };
    }
    if (fid === "5.4") {
      const lam = f("lam");
      if (!(lam < 0)) throw new Error("回归速度 λ 必须为负数（< 0）");
      const hl = -Math.log(2) / lam;
      return {
        results: [{ label: "均值回归半衰期（期数/天）", value: hl.toFixed(2), highlight: true }],
        call: `qm.time_series.half_life(${lam})`,
      };
    }
    if (fid === "5.5") {
      const omega = f("omega"), alpha = f("alpha"), beta = f("beta"), prevR = f("prev_return"), prevVol = f("prev_vol");
      if (!(omega > 0) || alpha < 0 || beta < 0) throw new Error("需要 ω > 0，α ≥ 0，β ≥ 0");
      if (!(alpha + beta < 1)) throw new Error("平稳 GARCH(1,1) 要求 α + β < 1");
      if (!(prevVol > 0)) throw new Error("昨日日波动率必须 > 0");
      const lrVar = omega / (1 - alpha - beta);
      const nextVar = omega + alpha * prevR * prevR + beta * prevVol * prevVol;
      return {
        results: [
          { label: "下一日预测波动率 σ_t", value: `${(Math.sqrt(nextVar) * 100).toFixed(2)}%（年化 ${(Math.sqrt(nextVar * 252) * 100).toFixed(2)}%）`, highlight: true },
          { label: "长期均衡日波动率", value: `${(Math.sqrt(lrVar) * 100).toFixed(2)}%（持久度 α+β = ${(alpha + beta).toFixed(3)}）` },
        ],
        call: `qm.time_series.garch_next_variance(${omega}, ${alpha}, ${beta}, ${prevR}, ${(prevVol * prevVol).toPrecision(6)})`,
      };
    }
    if (fid === "6.1") {
      const t = f("t"), sigma = f("sigma");
      if (t < 0 || sigma < 0) throw new Error("步数 t 与标准差 σ 必须 >= 0");
      const dist = sigma * Math.sqrt(t);
      const v = t * sigma * sigma;
      return {
        results: [
          { label: "典型偏离距离 σ√t", value: dist.toFixed(4), highlight: true },
          { label: "累计方差 t·σ²", value: v.toFixed(4) },
        ],
        call: `qm.stochastic.random_walk_typical_distance(${t}, ${sigma})`,
      };
    }
    if (fid === "6.3") {
      const s0 = f("s0"), mu = f("mu"), sigma = f("sigma"), t = f("t");
      if (!(s0 > 0) || sigma < 0 || t < 0) throw new Error("需要 S₀ > 0，σ ≥ 0，T ≥ 0");
      const expP = s0 * Math.exp(mu * t);
      const logD = mu - 0.5 * sigma * sigma;
      const medP = s0 * Math.exp(logD * t);
      return {
        results: [
          { label: "期末期望价格 E[S_T]", value: expP.toFixed(2), highlight: true },
          { label: "期末中位数价格 / 对数漂移", value: `${medP.toFixed(2)}（μ - σ²/2 = ${(logD * 100).toFixed(2)}%）` },
        ],
        call: `qm.stochastic.gbm_expected_price(${s0}, ${mu}, ${t})`,
      };
    }
    if (fid === "6.5") {
      const st = i("start"), tg = i("target"), p = f("p");
      if (st < 0 || tg <= 0 || st > tg) throw new Error("需要满足 0 ≤ 初始本金 ≤ 目标资金且目标 > 0");
      if (!(p > 0 && p < 1)) throw new Error("单局胜率 p 必须在 (0, 1) 内");
      let win, callStr;
      if (Math.abs(p - 0.5) < 1e-9) {
        win = st / tg;
        callStr = `qm.stochastic.gamblers_ruin_win_probability(${st}, ${tg})`;
      } else {
        const r = (1 - p) / p;
        win = (1 - Math.pow(r, st)) / (1 - Math.pow(r, tg));
        callStr = `qm.stochastic.gamblers_ruin_unfair(${st}, ${tg}, ${p})`;
      }
      return {
        results: [
          { label: `达到目标 ${tg} 的胜率`, value: `${(win * 100).toFixed(2)}%`, highlight: true },
          { label: "破产归零概率", value: `${((1 - win) * 100).toFixed(2)}%` },
        ],
        call: callStr,
      };
    }
    if (fid === "7.1") {
      const S = f("S"), K = f("K"), r = f("r"), sigma = f("sigma"), T = f("T");
      if (!(S > 0 && K > 0 && sigma > 0 && T > 0)) throw new Error("S、K、σ、T 必须大于 0");
      const c = bsCall(S, K, r, sigma, T);
      const p = bsPut(S, K, r, sigma, T);
      return {
        results: [
          { label: "看涨期权理论价 Call", value: c.toFixed(4), highlight: true },
          { label: "看跌期权理论价 Put", value: p.toFixed(4) },
        ],
        call: `qm.derivatives.black_scholes_call(${S}, ${K}, ${r}, ${sigma}, ${T})`,
      };
    }
    if (fid === "7.2") {
      const call = f("call"), S = f("S"), K = f("K"), r = f("r"), T = f("T");
      if (!(S > 0 && K > 0 && T >= 0)) throw new Error("S、K 必须 > 0 且 T >= 0");
      const p = call - S + K * Math.exp(-r * T);
      return {
        results: [{ label: "平价推算看跌期权价 Put", value: p.toFixed(4), highlight: true }],
        call: `qm.derivatives.put_from_call(${call}, ${S}, ${K}, ${r}, ${T})`,
      };
    }
    if (fid === "7.3") {
      const S = f("S"), K = f("K"), r = f("r"), sigma = f("sigma"), T = f("T");
      if (!(S > 0 && K > 0 && sigma > 0 && T > 0)) throw new Error("S、K、σ、T 必须大于 0");
      const sqrtT = Math.sqrt(T);
      const d1 = (Math.log(S / K) + (r + 0.5 * sigma * sigma) * T) / (sigma * sqrtT);
      const d2 = d1 - sigma * sqrtT;
      const pdf1 = normPdf(d1);
      const d = normCdf(d1);
      const g = pdf1 / (S * sigma * sqrtT);
      const v = S * pdf1 * sqrtT;
      const th = -(S * pdf1 * sigma) / (2 * sqrtT) - r * K * Math.exp(-r * T) * normCdf(d2);
      const rh = K * T * Math.exp(-r * T) * normCdf(d2);
      return {
        results: [
          { label: "Delta (Call) / Gamma", value: `Δ = ${d.toFixed(4)}   ·   Γ = ${g.toFixed(5)}`, highlight: true },
          { label: "Vega / Theta(年) / Rho", value: `ν = ${v.toFixed(2)}   ·   Θ = ${th.toFixed(2)}   ·   ρ = ${rh.toFixed(2)}` },
        ],
        call: `qm.derivatives.delta(${S}, ${K}, ${r}, ${sigma}, ${T}, 'call')`,
      };
    }
    if (fid === "7.4") {
      const price = f("price"), S = f("S"), K = f("K"), r = f("r"), T = f("T");
      if (!(S > 0 && K > 0 && T > 0)) throw new Error("S、K、T 必须大于 0");
      const iv = impliedVolCall(price, S, K, r, T);
      return {
        results: [{ label: "隐含年化波动率 IV", value: `${(iv * 100).toFixed(2)}%`, highlight: true }],
        call: `qm.derivatives.implied_vol(${price}, ${S}, ${K}, ${r}, ${T}, 'call')`,
      };
    }
    if (fid === "7.5") {
      const g = f("gamma_"), S = f("S"), rv = f("realized_vol"), iv = f("implied_vol_"), dt = f("dt");
      if (g < 0 || !(S > 0) || rv < 0 || iv < 0 || dt < 0) throw new Error("请检查非负参数");
      const pnl = 0.5 * g * S * S * (rv * rv - iv * iv) * dt;
      const be = iv * S * Math.sqrt(dt);
      return {
        results: [
          { label: "Gamma-Theta 净盈亏", value: `${pnl >= 0 ? "+" : ""}${pnl.toFixed(4)}`, highlight: true },
          { label: "盈亏平衡单期波幅 ±ΔS", value: `±${be.toFixed(3)}（±${((be / S) * 100).toFixed(2)}%）` },
        ],
        call: `qm.derivatives.gamma_pnl(${g}, ${S}, ${rv}, ${iv}, ${dt})`,
      };
    }
    if (fid === "8.1") {
      const bi = f("beta_i"), rf = f("rf"), mr = f("market_return");
      const er = rf + bi * (mr - rf);
      return {
        results: [{ label: "CAPM 预期收益率 E[R_i]", value: `${(er * 100).toFixed(2)}%`, highlight: true }],
        call: `qm.risk.capm_expected_return(${bi}, ${rf}, ${mr})`,
      };
    }
    if (fid === "8.3") {
      const sr = f("sr_period"), p = f("periods_per_year");
      if (!(p > 0)) throw new Error("每年周期数必须 > 0");
      const ann = sr * Math.sqrt(p);
      return {
        results: [{ label: "年化夏普比率", value: ann.toFixed(3), highlight: true }],
        call: `qm.risk.annualize_sharpe(${sr}, ${p})`,
      };
    }
    if (fid === "8.4") {
      const p = f("p"), b = f("b");
      if (!(p >= 0 && p <= 1) || !(b > 0)) throw new Error("胜率 p 须在 [0, 1]，赔率 b 须 > 0");
      const kf = (b * p - (1 - p)) / b;
      return {
        results: [
          { label: "满凯利最优仓位 f*", value: `${(kf * 100).toFixed(2)}%`, highlight: true },
          { label: "实战推荐半凯利（0.5 f*）", value: `${(Math.max(0, kf * 0.5) * 100).toFixed(2)}%` },
        ],
        call: `qm.risk.kelly_bet_fraction(${p}, ${b})`,
      };
    }
    if (fid === "8.5") {
      const val = f("value"), sigma = f("sigma"), conf = f("confidence");
      if (!(val > 0) || !(sigma >= 0) || !(conf > 0.5 && conf < 1)) throw new Error("需要净值 > 0、波动率 ≥ 0、置信度 ∈ (0.5, 1)");
      const z = normPpf(conf);
      const vr = z * sigma * val;
      const es = (sigma * normPdf(z) / (1 - conf)) * val;
      return {
        results: [
          { label: `${(conf * 100).toFixed(0)}% 在险价值 VaR`, value: formatMoney(vr), highlight: true },
          { label: `${(conf * 100).toFixed(0)}% 预期亏空 ES (CVaR)`, value: formatMoney(es) },
        ],
        call: `qm.risk.parametric_var(${sigma}, ${val}, ${conf})`,
      };
    }
    if (fid === "9.1") {
      const bid = f("bid"), ask = f("ask");
      if (!(bid > 0 && ask > 0 && ask >= bid)) throw new Error("需要 0 < Bid ≤ Ask");
      const mid = 0.5 * (bid + ask);
      const bps = ((ask - bid) / mid) * 1e4;
      return {
        results: [
          { label: "中间价 Mid / 价差 Spread", value: `${mid.toFixed(4)}   ·   ${bps.toFixed(2)} bps`, highlight: true },
          { label: "单边半价差成本", value: `${(bps / 2).toFixed(2)} bps` },
        ],
        call: `qm.microstructure.spread_bps(${bid}, ${ask})`,
      };
    }
    if (fid === "9.2") {
      const bid = f("bid"), ask = f("ask"), qb = f("bid_size"), qa = f("ask_size");
      if (!(qb >= 0 && qa >= 0 && qb + qa > 0)) throw new Error("双边挂单量须非负且总和 > 0");
      const imb = qb / (qb + qa);
      const wmid = (bid * qa + ask * qb) / (qb + qa);
      return {
        results: [
          { label: "订单簿失衡度 I", value: `${imb.toFixed(4)}（买盘占 ${(imb * 100).toFixed(1)}%）`, highlight: true },
          { label: "加权中间价 Weighted Mid", value: wmid.toFixed(4) },
        ],
        call: `qm.microstructure.weighted_mid(${bid}, ${ask}, ${qb}, ${qa})`,
      };
    }
    if (fid === "9.3") {
      const sigma = f("sigma"), q = f("order_size"), v = f("daily_volume"), y = f("y");
      if (sigma < 0 || q < 0 || !(v > 0) || !(y > 0)) throw new Error("请检查参数（V > 0，Y > 0，σ、Q ≥ 0）");
      const imp = y * sigma * Math.sqrt(q / v);
      return {
        results: [{ label: "预计价格冲击 ΔP / P", value: `${(imp * 100).toFixed(3)}%（${(imp * 10000).toFixed(1)} bps）`, highlight: true }],
        call: `qm.microstructure.sqrt_impact(${sigma}, ${q}, ${v}, ${y})`,
      };
    }
    if (fid === "9.5") {
      const s = f("mid"), q = f("inventory"), gamma = f("gamma"), sigma = f("sigma"), tl = f("time_left"), k = f("k");
      if (!(gamma > 0 && sigma >= 0 && tl >= 0 && k > 0)) throw new Error("需要 γ > 0，k > 0，σ ≥ 0，剩余时间 ≥ 0");
      const rPrice = s - q * gamma * sigma * sigma * tl;
      const sp = gamma * sigma * sigma * tl + (2 / gamma) * Math.log(1 + gamma / k);
      const bidQ = rPrice - sp / 2;
      const askQ = rPrice + sp / 2;
      return {
        results: [
          { label: "最优做市双边报价 (Bid / Ask)", value: `${bidQ.toFixed(3)}  /  ${askQ.toFixed(3)}`, highlight: true },
          { label: "保留价 r / 最优价差 δ", value: `r = ${rPrice.toFixed(3)}   ·   δ = ${sp.toFixed(3)}` },
        ],
        call: `qm.microstructure.as_quotes(${s}, ${q}, ${gamma}, ${sigma}, ${tl}, ${k})`,
      };
    }
    if (fid === "10.3") {
      const n = i("n_trials"), std = f("sr_std");
      if (n < 2 || !(std >= 0)) throw new Error("尝试次数 N 须 >= 2 且 σ(SR) ≥ 0");
      const emax = std * ((1 - EULER_GAMMA) * normPpf(1 - 1 / n) + EULER_GAMMA * normPpf(1 - 1 / (n * Math.E)));
      return {
        results: [{ label: "随机策略期望最大夏普 SR₀", value: emax.toFixed(3), highlight: true }],
        call: `qm.research.expected_max_sharpe(${n}, ${std})`,
      };
    }
    if (fid === "10.4") {
      const tp = i("tp"), fp = i("fp"), fn = i("fn");
      if (tp < 0 || fp < 0 || fn < 0) throw new Error("TP / FP / FN 必须为非负整数");
      const p = tp + fp > 0 ? tp / (tp + fp) : 0;
      const r = tp + fn > 0 ? tp / (tp + fn) : 0;
      const f1 = p + r > 0 ? (2 * p * r) / (p + r) : 0;
      return {
        results: [
          { label: "精确率 P / 召回率 R", value: `P = ${(p * 100).toFixed(2)}%   ·   R = ${(r * 100).toFixed(2)}%`, highlight: true },
          { label: "F1 分数", value: f1.toFixed(4) },
        ],
        call: `qm.research.f1_score(${tp}, ${fp}, ${fn})`,
      };
    }

    throw new Error(`暂不支持公式 ${fid} 的在线试算`);
  }

  global.QTMathCalc = { run };
})(typeof window !== "undefined" ? window : globalThis);
