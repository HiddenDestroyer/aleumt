// 📡 Trading signals: https://194-242-56-10.sslip.io/m/gh
"use strict";

const STORAGE_MASTERY_KEY = "qtmath-cn-mastered-v1";
const STORAGE_SCHEME_KEY = "color-scheme";

const state = {
  data: null,
  hasBackendApi: false,
  flatFormulas: [],
  formulaById: new Map(),
  selectedRoleId: null,
  selectedPathId: null,
  filterMode: "all", // all | calc | unmastered | mastered
  query: "",
  mastered: new Set(),
  activeFormulaId: null,
  calcTimer: null,
  toastTimer: null,
};

const els = {
  sheet: document.getElementById("sheet"),
  loadingState: document.getElementById("loadingState"),
  emptyState: document.getElementById("emptyState"),
  rolesGrid: document.getElementById("rolesGrid"),
  clearRoleBtn: document.getElementById("clearRoleBtn"),
  levelJumps: document.getElementById("levelJumps"),
  searchInput: document.getElementById("searchInput"),
  searchClearBtn: document.getElementById("searchClearBtn"),
  activeBanner: document.getElementById("activeBanner"),
  activeBannerText: document.getElementById("activeBannerText"),
  resetAllBtn: document.getElementById("resetAllBtn"),
  emptyResetBtn: document.getElementById("emptyResetBtn"),
  masteryCount: document.getElementById("masteryCount"),
  masteryBarWrap: document.getElementById("masteryBarWrap"),
  masteryFill: document.getElementById("masteryFill"),
  masteryHint: document.getElementById("masteryHint"),
  countAll: document.getElementById("countAll"),
  countCalc: document.getElementById("countCalc"),
  pathsList: document.getElementById("pathsList"),
  resourcesList: document.getElementById("resourcesList"),
  themeToggleBtn: document.getElementById("themeToggleBtn"),
  openTutorBtn: document.getElementById("openTutorBtn"),
  toast: document.getElementById("toast"),

  formulaDialog: document.getElementById("formulaDialog"),
  modalLevelBadge: document.getElementById("modalLevelBadge"),
  modalIdBadge: document.getElementById("modalIdBadge"),
  modalLevelName: document.getElementById("modalLevelName"),
  modalTitle: document.getElementById("modalTitle"),
  modalMasterBtn: document.getElementById("modalMasterBtn"),
  modalPrevBtn: document.getElementById("modalPrevBtn"),
  modalNextBtn: document.getElementById("modalNextBtn"),
  modalCloseBtn: document.getElementById("modalCloseBtn"),
  modalMath: document.getElementById("modalMath"),
  modalFormulaPlain: document.getElementById("modalFormulaPlain"),
  modalMeans: document.getElementById("modalMeans"),
  modalPays: document.getElementById("modalPays"),
  modalInterviewQ: document.getElementById("modalInterviewQ"),
  modalInterviewA: document.getElementById("modalInterviewA"),
  modalAnswerDetails: document.getElementById("modalAnswerDetails"),
  modalCodeFile: document.getElementById("modalCodeFile"),
  modalCode: document.getElementById("modalCode"),
  copyCodeBtn: document.getElementById("copyCodeBtn"),

  calcPanel: document.getElementById("calcPanel"),
  calcTitle: document.getElementById("calcTitle"),
  calcFn: document.getElementById("calcFn"),
  calcForm: document.getElementById("calcForm"),
  calcResetBtn: document.getElementById("calcResetBtn"),
  calcError: document.getElementById("calcError"),
  calcResults: document.getElementById("calcResults"),
  calcCallWrap: document.getElementById("calcCallWrap"),
  calcCall: document.getElementById("calcCall"),

  tutorDialog: document.getElementById("tutorDialog"),
  tutorPromptCode: document.getElementById("tutorPromptCode"),
  copyTutorBtn: document.getElementById("copyTutorBtn"),
  tutorCloseBtn: document.getElementById("tutorCloseBtn"),
};

/* ==========================================================================
   工具函数：Top-Layer 对话框关闭回退 & 明暗主题切换（Modern Web Guidance）
   ========================================================================== */

let supportsDisplayTransition;
function canTransitionDisplay() {
  if (supportsDisplayTransition !== undefined) return supportsDisplayTransition;
  if (!window.CSS?.supports?.("transition-behavior", "allow-discrete") || !document.body) {
    return false;
  }
  const probe = document.createElement("div");
  probe.style.cssText = "transition: display 1s allow-discrete !important; display: block;";
  document.body.appendChild(probe);
  getComputedStyle(probe).display;
  probe.style.display = "none";
  supportsDisplayTransition = getComputedStyle(probe).display === "block";
  probe.remove();
  return supportsDisplayTransition;
}

function supportsTopLayerExit() {
  return Boolean(window.CSS?.supports?.("overlay", "auto")) && canTransitionDisplay();
}

async function closeDialogSmoothly(dialog) {
  if (!dialog.open) return;
  if (!supportsTopLayerExit()) {
    dialog.setAttribute("data-closing", "");
    const animations = dialog.getAnimations({ subtree: true });
    if (animations.length > 0) {
      await Promise.race([
        Promise.allSettled(animations.map((a) => a.finished)),
        new Promise((r) => setTimeout(r, 400)),
      ]);
    }
    if (!dialog.hasAttribute("data-closing")) return;
    dialog.removeAttribute("data-closing");
  }
  dialog.close();
}

function enhanceDialog(dialog) {
  // 拦截原生 cancel（Esc / closedby），统一走平滑退场
  dialog.addEventListener("cancel", (event) => {
    event.preventDefault();
    closeDialogSmoothly(dialog);
  });

  // Safari 等不支持 closedby 属性的浏览器回退：点击遮罩关闭
  if (!("closedBy" in HTMLDialogElement.prototype)) {
    dialog.addEventListener("click", (event) => {
      if (event.target !== dialog) return;
      const rect = dialog.getBoundingClientRect();
      const inside =
        rect.top <= event.clientY &&
        event.clientY <= rect.top + rect.height &&
        rect.left <= event.clientX &&
        event.clientX <= rect.left + rect.width;
      if (!inside) closeDialogSmoothly(dialog);
    });
  }
}

function getSystemScheme() {
  return window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
}

function getStoredScheme() {
  try {
    const val = localStorage.getItem(STORAGE_SCHEME_KEY);
    return val === "light" || val === "dark" ? val : null;
  } catch (_) {
    return null;
  }
}

function applySchemeMeta(scheme) {
  const meta = document.querySelector('meta[name="color-scheme"]');
  if (meta) meta.content = scheme || "light dark";
}

function toggleColorScheme() {
  const sys = getSystemScheme();
  const rendered = getStoredScheme() || sys;
  const target = rendered === "dark" ? "light" : "dark";
  try {
    if (target === sys) {
      localStorage.removeItem(STORAGE_SCHEME_KEY);
      applySchemeMeta(null);
    } else {
      localStorage.setItem(STORAGE_SCHEME_KEY, target);
      applySchemeMeta(target);
    }
  } catch (_) {
    applySchemeMeta(target);
  }
}

window.addEventListener("storage", (event) => {
  if (event.key === STORAGE_SCHEME_KEY) {
    applySchemeMeta(event.newValue);
  }
});

/* ==========================================================================
   本地掌握进度持久化 & 提示条
   ========================================================================== */

function loadMastery() {
  try {
    const raw = localStorage.getItem(STORAGE_MASTERY_KEY);
    if (!raw) return;
    const arr = JSON.parse(raw);
    if (Array.isArray(arr)) {
      arr.forEach((id) => state.mastered.add(String(id)));
    }
  } catch (_) {}
}

function saveMastery() {
  try {
    localStorage.setItem(STORAGE_MASTERY_KEY, JSON.stringify([...state.mastered]));
  } catch (_) {}
}

function showToast(msg) {
  clearTimeout(state.toastTimer);
  els.toast.textContent = msg;
  els.toast.hidden = false;
  state.toastTimer = setTimeout(() => {
    els.toast.hidden = true;
  }, 2000);
}

async function copyText(text, okMsg) {
  try {
    await navigator.clipboard.writeText(text);
    showToast(okMsg);
  } catch (_) {
    const ta = document.createElement("textarea");
    ta.value = text;
    ta.style.position = "fixed";
    ta.style.opacity = "0";
    document.body.appendChild(ta);
    ta.select();
    document.execCommand("copy");
    ta.remove();
    showToast(okMsg);
  }
}

/* ==========================================================================
   富文本与数学渲染（安全转义 + 支持有序列表、粗体、行内公式）
   ========================================================================== */

function escapeHtml(str) {
  return String(str)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

function renderInlineMarkdown(text) {
  let html = escapeHtml(text);
  // 粗体 **...**
  html = html.replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>");
  // 行内代码 `...`
  html = html.replace(/`([^`]+)`/g, "<code>$1</code>");
  // 行内 LaTeX $...$
  if (window.katex) {
    html = html.replace(/\$([^$\n]+)\$/g, (_, expr) => {
      try {
        const decoded = expr.replaceAll("&amp;", "&").replaceAll("&lt;", "<").replaceAll("&gt;", ">");
        return window.katex.renderToString(decoded, { throwOnError: false, displayMode: false });
      } catch (_) {
        return `<code>${expr}</code>`;
      }
    });
  }
  return html;
}

function renderRichText(text) {
  const lines = String(text || "").split("\n");
  const out = [];
  let inOl = false;
  let inUl = false;

  const closeLists = () => {
    if (inOl) {
      out.push("</ol>");
      inOl = false;
    }
    if (inUl) {
      out.push("</ul>");
      inUl = false;
    }
  };

  for (const rawLine of lines) {
    const line = rawLine.trim();
    if (!line) {
      closeLists();
      continue;
    }
    const olMatch = line.match(/^\d+\.\s+(.+)$/);
    const ulMatch = line.match(/^[-*]\s+(.+)$/);
    if (olMatch) {
      if (inUl) {
        out.push("</ul>");
        inUl = false;
      }
      if (!inOl) {
        out.push("<ol>");
        inOl = true;
      }
      out.push(`<li>${renderInlineMarkdown(olMatch[1])}</li>`);
    } else if (ulMatch) {
      if (inOl) {
        out.push("</ol>");
        inOl = false;
      }
      if (!inUl) {
        out.push("<ul>");
        inUl = true;
      }
      out.push(`<li>${renderInlineMarkdown(ulMatch[1])}</li>`);
    } else {
      closeLists();
      out.push(`<p>${renderInlineMarkdown(line)}</p>`);
    }
  }
  closeLists();
  return out.join("");
}

/* ==========================================================================
   筛选逻辑与主界面渲染
   ========================================================================== */

function getActiveLevelSet() {
  if (state.selectedRoleId) {
    const role = state.data.roles.find((r) => r.id === state.selectedRoleId);
    return role ? new Set(role.levels) : null;
  }
  if (state.selectedPathId) {
    const path = state.data.paths.find((p) => p.id === state.selectedPathId);
    return path ? new Set(path.levels) : null;
  }
  return null;
}

function formulaMatches(fm, levelObj, q) {
  if (state.filterMode === "calc" && !fm.calculator) return false;
  if (state.filterMode === "mastered" && !state.mastered.has(fm.id)) return false;
  if (state.filterMode === "unmastered" && state.mastered.has(fm.id)) return false;

  if (!q) return true;
  const hay = [
    fm.id,
    fm.name,
    fm.formula,
    fm.means,
    fm.pays,
    fm.interview,
    fm.means_full,
    fm.pays_full,
    fm.interview_q,
    levelObj.name,
    levelObj.tools,
  ]
    .join(" ")
    .toLowerCase();
  return hay.includes(q);
}

function updateProgressUI() {
  const total = state.flatFormulas.length || 50;
  const done = state.mastered.size;
  const pct = Math.round((done / total) * 100);

  els.masteryCount.textContent = `${done} / ${total}`;
  els.masteryBarWrap.setAttribute("aria-valuenow", String(done));
  els.masteryFill.style.width = `${pct}%`;

  if (done === 0) {
    els.masteryHint.textContent = "从第 1 关起步，绝大多数交易员卡在第 2 关。";
  } else if (done < 15) {
    els.masteryHint.textContent = `已掌握 ${pct}%，打牢概率统计基础是量化研究的第一道分水岭。`;
  } else if (done < 35) {
    els.masteryHint.textContent = `已掌握 ${pct}%，进度过半在望，可以结合右侧试算器边算边学。`;
  } else if (done < total) {
    els.masteryHint.textContent = `已掌握 ${pct}%，冲刺最后几关（尤其是第 10 关的样本外验证）。`;
  } else {
    els.masteryHint.textContent = "全部 50 个核心公式已打卡完成，祝实盘稳健！";
  }
}

function renderRoles() {
  els.rolesGrid.innerHTML = "";
  for (const role of state.data.roles) {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "role-card" + (state.selectedRoleId === role.id ? " is-selected" : "");
    btn.setAttribute("aria-pressed", String(state.selectedRoleId === role.id));
    btn.innerHTML = `
      <div class="role-top">
        <span class="role-name">${escapeHtml(role.name)}</span>
        <span class="role-levels">L${role.levels.join("·")}</span>
      </div>
      <p class="role-desc">${escapeHtml(role.desc)}</p>
    `;
    btn.addEventListener("click", () => {
      state.selectedPathId = null;
      state.selectedRoleId = state.selectedRoleId === role.id ? null : role.id;
      renderAll();
    });
    els.rolesGrid.appendChild(btn);
  }
  els.clearRoleBtn.hidden = !state.selectedRoleId && !state.selectedPathId;
}

function renderLevelJumps(activeLevelSet) {
  els.levelJumps.innerHTML = "";
  for (const lv of state.data.levels) {
    const masteredInLevel = lv.formulas.filter((f) => state.mastered.has(f.id)).length;
    const isComplete = masteredInLevel === lv.formulas.length;
    const isDimmed = activeLevelSet && !activeLevelSet.has(lv.level);
    const a = document.createElement("a");
    a.className = "jump-btn" + (isComplete ? " is-complete" : "") + (isDimmed ? " is-dimmed" : "");
    a.href = `#level-${lv.level}`;
    a.textContent = `L${lv.level}`;
    a.title = `第 ${lv.level} 关 · ${lv.name}（已掌握 ${masteredInLevel}/${lv.formulas.length}）`;
    a.addEventListener("click", (e) => {
      if (activeLevelSet && !activeLevelSet.has(lv.level)) {
        e.preventDefault();
        state.selectedRoleId = null;
        state.selectedPathId = null;
        renderAll();
        document.getElementById(`level-${lv.level}`)?.scrollIntoView({ behavior: "smooth" });
      }
    });
    els.levelJumps.appendChild(a);
  }
}

function renderSheet() {
  const activeLevelSet = getActiveLevelSet();
  const q = state.query.trim().toLowerCase();

  // 更新筛选提示条
  const parts = [];
  if (state.selectedRoleId) {
    const r = state.data.roles.find((x) => x.id === state.selectedRoleId);
    if (r) parts.push(`岗位聚焦：${r.name}（第 ${r.levels.join("、")} 关）`);
  }
  if (state.selectedPathId) {
    const p = state.data.paths.find((x) => x.id === state.selectedPathId);
    if (p) parts.push(`学习路径：${p.name}（第 ${p.levels.join("、")} 关）`);
  }
  if (state.filterMode === "calc") parts.push("仅显示支持本地 qtmath 实时试算的公式");
  if (state.filterMode === "mastered") parts.push("仅显示已掌握公式");
  if (state.filterMode === "unmastered") parts.push("仅显示未掌握公式");
  if (q) parts.push(`搜索：“${state.query.trim()}”`);

  els.activeBanner.hidden = parts.length === 0;
  els.activeBannerText.textContent = parts.join("  ·  ");

  els.sheet.innerHTML = "";
  let visibleLevels = [];

  for (const lv of state.data.levels) {
    if (activeLevelSet && !activeLevelSet.has(lv.level)) continue;
    const matchedFormulas = lv.formulas.filter((fm) => formulaMatches(fm, lv, q));
    if (matchedFormulas.length === 0) continue;
    visibleLevels.push({ lv, matchedFormulas });
  }

  els.emptyState.hidden = visibleLevels.length > 0;

  visibleLevels.forEach(({ lv, matchedFormulas }, idx) => {
    const masteredCount = lv.formulas.filter((f) => state.mastered.has(f.id)).length;
    const isComplete = masteredCount === lv.formulas.length;

    const section = document.createElement("section");
    section.id = `level-${lv.level}`;
    section.className = "level-block" + (activeLevelSet?.has(lv.level) ? " is-role-focus" : "");

    const header = document.createElement("div");
    header.className = "level-header";
    header.innerHTML = `
      <div class="level-title-row">
        <span class="level-pill">第 ${lv.level} 关</span>
        <h2 class="level-name">${escapeHtml(lv.name)}</h2>
        <span class="level-tagline">${escapeHtml(lv.tagline)}</span>
      </div>
      <div class="level-meta">
        <span class="level-tools">工具：${escapeHtml(lv.tools)}</span>
        <span class="level-done ${isComplete ? "is-complete" : ""}">${masteredCount}/${lv.formulas.length}</span>
      </div>
    `;
    section.appendChild(header);

    const grid = document.createElement("div");
    grid.className = "cards-grid";

    for (const fm of matchedFormulas) {
      const isMastered = state.mastered.has(fm.id);
      const card = document.createElement("article");
      card.className = "formula-card" + (isMastered ? " is-mastered" : "");
      card.tabIndex = 0;
      card.setAttribute("role", "button");
      card.setAttribute("aria-label", `查看公式 ${fm.id} ${fm.name}`);

      card.innerHTML = `
        <div class="card-top">
          <div class="card-heading">
            <span class="card-id">${escapeHtml(fm.id)}</span>
            <h3 class="card-title">${escapeHtml(fm.name)}</h3>
          </div>
          <div class="card-actions">
            ${fm.calculator ? '<span class="calc-tag" title="支持本地 qtmath 实时试算">试算</span>' : ""}
            <button type="button" class="check-btn" title="${isMastered ? "取消已掌握" : "标记为已掌握"}" aria-label="${isMastered ? "取消已掌握" : "标记为已掌握"}" aria-pressed="${isMastered}">✓</button>
          </div>
        </div>
        <div class="card-formula">${escapeHtml(fm.formula)}</div>
        <div class="card-rows">
          <div class="card-row"><strong>含义</strong>${escapeHtml(fm.means)}</div>
          <div class="card-row"><strong>实战</strong>${escapeHtml(fm.pays)}</div>
          <div class="card-row card-row-interview"><strong>面试</strong>${escapeHtml(fm.interview)}</div>
        </div>
      `;

      const checkBtn = card.querySelector(".check-btn");
      checkBtn.addEventListener("click", (e) => {
        e.stopPropagation();
        toggleMastered(fm.id);
      });

      card.addEventListener("click", () => openFormulaModal(fm.id));
      card.addEventListener("keydown", (e) => {
        if (e.key === "Enter" || e.key === " ") {
          e.preventDefault();
          openFormulaModal(fm.id);
        }
      });

      grid.appendChild(card);
    }

    section.appendChild(grid);
    els.sheet.appendChild(section);

    if (idx < visibleLevels.length - 1) {
      const arrow = document.createElement("div");
      arrow.className = "level-connector";
      arrow.setAttribute("aria-hidden", "true");
      arrow.textContent = "↓";
      els.sheet.appendChild(arrow);
    }
  });

  renderLevelJumps(activeLevelSet);
}

function renderFooter() {
  els.pathsList.innerHTML = "";
  for (const p of state.data.paths) {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "path-item";
    btn.innerHTML = `<strong>${escapeHtml(p.name)}</strong><span>${escapeHtml(p.summary)}</span>`;
    btn.addEventListener("click", () => {
      state.selectedRoleId = null;
      state.selectedPathId = p.id === "all" ? null : p.id;
      renderAll();
      els.sheet.scrollIntoView({ behavior: "smooth" });
    });
    els.pathsList.appendChild(btn);
  }

  els.resourcesList.innerHTML = "";
  for (const r of state.data.resources) {
    const li = document.createElement("li");
    li.innerHTML = `✓ <a href="${escapeHtml(r.url)}" target="_blank" rel="noopener noreferrer">${escapeHtml(r.name)}</a><span>— ${escapeHtml(r.desc)}</span>`;
    els.resourcesList.appendChild(li);
  }
}

function renderAll() {
  renderRoles();
  renderSheet();
  updateProgressUI();
}

function toggleMastered(fid) {
  if (state.mastered.has(fid)) {
    state.mastered.delete(fid);
  } else {
    state.mastered.add(fid);
  }
  saveMastery();
  renderAll();
  if (state.activeFormulaId === fid) {
    updateModalMasterBtn(fid);
  }
}

/* ==========================================================================
   公式详情模态框 + 本地 qtmath 实时试算器
   ========================================================================== */

function updateModalMasterBtn(fid) {
  const done = state.mastered.has(fid);
  els.modalMasterBtn.textContent = done ? "✓ 已掌握" : "标记为已掌握";
  els.modalMasterBtn.classList.toggle("btn-mastered", done);
}

function openFormulaModal(fid) {
  const item = state.formulaById.get(fid);
  if (!item) return;
  const { fm, lv, index } = item;
  state.activeFormulaId = fid;

  els.modalLevelBadge.textContent = `第 ${lv.level} 关`;
  els.modalIdBadge.textContent = fm.id;
  els.modalLevelName.textContent = lv.name;
  els.modalTitle.textContent = fm.name;
  updateModalMasterBtn(fid);

  els.modalPrevBtn.disabled = index <= 0;
  els.modalNextBtn.disabled = index >= state.flatFormulas.length - 1;

  // 渲染核心公式（优先 KaTeX，离线自动降级为 Unicode 公式）
  if (window.katex && fm.latex) {
    try {
      els.modalMath.innerHTML = window.katex.renderToString(fm.latex, {
        displayMode: true,
        throwOnError: false,
      });
      els.modalFormulaPlain.textContent = fm.formula;
      els.modalFormulaPlain.hidden = false;
    } catch (_) {
      els.modalMath.textContent = fm.formula;
      els.modalFormulaPlain.hidden = true;
    }
  } else {
    els.modalMath.textContent = fm.formula;
    els.modalFormulaPlain.hidden = true;
  }

  els.modalMeans.innerHTML = renderRichText(fm.means_full);
  els.modalPays.innerHTML = renderRichText(fm.pays_full);
  els.modalInterviewQ.innerHTML = renderRichText(fm.interview_q);
  els.modalInterviewA.innerHTML = renderRichText(fm.interview_a || "详见速查表解析。");
  els.modalAnswerDetails.open = false;

  els.modalCodeFile.textContent = lv.code_file || "qtmath";
  els.modalCode.textContent = fm.code || "# 参见 qtmath 模块源码";

  setupCalculator(fm);

  if (!els.formulaDialog.open) {
    els.formulaDialog.showModal();
  }
  document.getElementById("modalBody").scrollTop = 0;
}

function setupCalculator(fm) {
  if (!fm.calculator) {
    els.calcPanel.hidden = true;
    return;
  }
  const cfg = fm.calculator;
  els.calcPanel.hidden = false;
  els.calcTitle.textContent = `实时在线试算 · ${cfg.title}`;
  els.calcFn.textContent = cfg.fn_label;
  els.calcForm.innerHTML = "";
  els.calcError.hidden = true;

  for (const field of cfg.fields) {
    const wrap = document.createElement("div");
    wrap.className = "calc-field";
    const inputId = `calc-input-${field.name}`;
    const label = document.createElement("label");
    label.htmlFor = inputId;
    label.textContent = field.label;

    const input = document.createElement("input");
    input.id = inputId;
    input.name = field.name;
    input.type = "number";
    input.value = String(field.default);
    if (field.step !== undefined) input.step = String(field.step);
    if (field.min !== undefined) input.min = String(field.min);
    if (field.max !== undefined) input.max = String(field.max);

    input.addEventListener("input", () => {
      clearTimeout(state.calcTimer);
      state.calcTimer = setTimeout(() => runLiveCalc(fm.id), 140);
    });

    wrap.append(label, input);
    els.calcForm.appendChild(wrap);
  }

  runLiveCalc(fm.id);
}

async function runLiveCalc(fid) {
  const item = state.formulaById.get(fid);
  if (!item?.fm.calculator) return;

  const params = {};
  for (const field of item.fm.calculator.fields) {
    const input = els.calcForm.querySelector(`[name="${field.name}"]`);
    const num = Number(input?.value);
    if (!Number.isFinite(num)) {
      els.calcError.textContent = `请输入有效的数字：${field.label}`;
      els.calcError.hidden = false;
      return;
    }
    params[field.name] = num;
  }

  try {
    let payload;
    if (state.hasBackendApi) {
      const resp = await fetch("/api/calc", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ formula_id: fid, params }),
      });
      payload = await resp.json();
      if (!resp.ok) {
        els.calcError.textContent = payload.error || "计算参数超出有效范围";
        els.calcError.hidden = false;
        return;
      }
    } else if (window.QTMathCalc) {
      payload = window.QTMathCalc.run(fid, params);
    } else {
      throw new Error("计算引擎未加载");
    }

    els.calcError.hidden = true;
    els.calcResults.innerHTML = "";
    for (const r of payload.results) {
      const box = document.createElement("div");
      box.className = "calc-res-item" + (r.highlight ? " is-highlight" : "");
      box.innerHTML = `
        <div class="calc-res-label">${escapeHtml(r.label)}</div>
        <div class="calc-res-value">${escapeHtml(r.value)}</div>
      `;
      els.calcResults.appendChild(box);
    }

    if (payload.call) {
      els.calcCall.textContent = payload.call;
      els.calcCallWrap.hidden = false;
    } else {
      els.calcCallWrap.hidden = true;
    }
  } catch (err) {
    els.calcError.textContent = err?.message || "计算参数超出有效范围";
    els.calcError.hidden = false;
  }
}

/* ==========================================================================
   事件绑定与初始化
   ========================================================================== */

function resetAllFilters() {
  state.selectedRoleId = null;
  state.selectedPathId = null;
  state.filterMode = "all";
  state.query = "";
  els.searchInput.value = "";
  els.searchClearBtn.hidden = true;
  document.querySelectorAll(".filter-pills .pill").forEach((btn) => {
    btn.classList.toggle("is-active", btn.dataset.filter === "all");
  });
  renderAll();
}

function bindEvents() {
  enhanceDialog(els.formulaDialog);
  enhanceDialog(els.tutorDialog);

  els.themeToggleBtn.addEventListener("click", toggleColorScheme);

  els.openTutorBtn.addEventListener("click", () => {
    els.tutorPromptCode.textContent = state.data?.tutor_prompt || "";
    els.tutorDialog.showModal();
  });

  els.copyTutorBtn.addEventListener("click", () => {
    copyText(state.data?.tutor_prompt || "", "已复制完整 AI 导师提示词，可直接粘贴给 AI");
  });

  els.tutorCloseBtn.addEventListener("click", () => closeDialogSmoothly(els.tutorDialog));
  els.modalCloseBtn.addEventListener("click", () => closeDialogSmoothly(els.formulaDialog));

  els.modalMasterBtn.addEventListener("click", () => {
    if (state.activeFormulaId) toggleMastered(state.activeFormulaId);
  });

  els.modalPrevBtn.addEventListener("click", () => {
    const cur = state.formulaById.get(state.activeFormulaId);
    if (cur && cur.index > 0) openFormulaModal(state.flatFormulas[cur.index - 1].id);
  });

  els.modalNextBtn.addEventListener("click", () => {
    const cur = state.formulaById.get(state.activeFormulaId);
    if (cur && cur.index < state.flatFormulas.length - 1) openFormulaModal(state.flatFormulas[cur.index + 1].id);
  });

  els.copyCodeBtn.addEventListener("click", () => {
    copyText(els.modalCode.textContent || "", "已复制 Python 代码");
  });

  els.calcResetBtn.addEventListener("click", () => {
    const cur = state.formulaById.get(state.activeFormulaId);
    if (cur) setupCalculator(cur.fm);
  });

  els.searchInput.addEventListener("input", (e) => {
    state.query = e.target.value;
    els.searchClearBtn.hidden = !state.query;
    renderSheet();
  });

  els.searchClearBtn.addEventListener("click", () => {
    state.query = "";
    els.searchInput.value = "";
    els.searchClearBtn.hidden = true;
    renderSheet();
    els.searchInput.focus();
  });

  document.querySelectorAll(".filter-pills .pill").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.filterMode = btn.dataset.filter;
      document.querySelectorAll(".filter-pills .pill").forEach((b) => {
        b.classList.toggle("is-active", b === btn);
      });
      renderSheet();
    });
  });

  els.clearRoleBtn.addEventListener("click", () => {
    state.selectedRoleId = null;
    state.selectedPathId = null;
    renderAll();
  });

  els.resetAllBtn.addEventListener("click", resetAllFilters);
  els.emptyResetBtn.addEventListener("click", resetAllFilters);

  // 全局键盘快捷键：/ 聚焦搜索；模态框打开时 ←/→ 切换上下公式
  document.addEventListener("keydown", (e) => {
    const tag = document.activeElement?.tagName;
    const isInput = tag === "INPUT" || tag === "TEXTAREA";

    if (e.key === "/" && !isInput && !els.formulaDialog.open && !els.tutorDialog.open) {
      e.preventDefault();
      els.searchInput.focus();
    } else if (els.formulaDialog.open && !isInput) {
      if (e.key === "ArrowLeft" && !els.modalPrevBtn.disabled) {
        e.preventDefault();
        els.modalPrevBtn.click();
      } else if (e.key === "ArrowRight" && !els.modalNextBtn.disabled) {
        e.preventDefault();
        els.modalNextBtn.click();
      }
    }
  });
}

async function init() {
  loadMastery();
  bindEvents();

  try {
    let data = null;
    try {
      const apiResp = await fetch("/api/content");
      if (apiResp.ok && (apiResp.headers.get("content-type") || "").includes("application/json")) {
        data = await apiResp.json();
        state.hasBackendApi = true;
      }
    } catch (_) {}

    if (!data) {
      const staticResp = await fetch("./data/content.json");
      if (!staticResp.ok) throw new Error("static load failed");
      data = await staticResp.json();
      state.hasBackendApi = false;
    }
    state.data = data;

    const runtimeInfo = document.getElementById("runtimeInfo");
    if (runtimeInfo) {
      runtimeInfo.innerHTML = state.hasBackendApi
        ? "本地运行模式 · 实时试算由本仓库 Python <code>qtmath</code>（numpy + scipy）驱动"
        : "纯静态网页模式 · 实时试算由浏览器端 <code>qtmath</code> 同源数学引擎即时计算";
    }

    state.flatFormulas = [];
    state.formulaById.clear();
    for (const lv of state.data.levels) {
      for (const fm of lv.formulas) {
        const index = state.flatFormulas.length;
        state.flatFormulas.push(fm);
        state.formulaById.set(fm.id, { fm, lv, index });
      }
    }

    els.countAll.textContent = String(state.data.stats.formulas);
    els.countCalc.textContent = String(state.data.stats.calculators);

    renderFooter();
    renderAll();
  } catch (_) {
    els.loadingState.textContent = "加载失败，请确认本地 serve.py 服务正在运行。";
  }
}

init();
