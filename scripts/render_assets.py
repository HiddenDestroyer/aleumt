#!/usr/bin/env python3
# 📡 Trading signals: https://194-242-56-10.sslip.io/m/gh
"""使用本地无头 Chrome 将中文 Banner（明/暗双版）与高清一图速查长图渲染到 assets/。"""
from __future__ import annotations

import html
import json
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets"
CONTENT_PATH = ROOT / "web" / "data" / "content.json"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def render_banner_html(theme: str) -> str:
    dark = theme == "dark"
    bg = "#0d1014" if dark else "#fafaf8"
    card_bg = "#14181f" if dark else "#ffffff"
    card_border = "#272d38" if dark else "#e5e7eb"
    pill_bg = "#1c212b" if dark else "#f3f4f6"
    pill_border = "#2d3544" if dark else "#e2e5ea"
    text = "#f4f5f7" if dark else "#111318"
    muted = "#9ca3af" if dark else "#4b5563"
    soft = "#7c8596" if dark else "#6b7280"
    blue = "#4c8dff" if dark else "#2563eb"
    shadow = "0 20px 50px rgba(0,0,0,0.45)" if dark else "0 18px 46px rgba(15,23,42,0.08)"
    divider = "#232934" if dark else "#eef0f3"
    dash = "#394150" if dark else "#cbd5e1"

    return f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<style>
  * {{ box-sizing: border-box; }}
  html, body {{
    margin: 0;
    padding: 0;
    width: 1280px;
    height: 400px;
    overflow: hidden;
    background: {bg};
    color: {text};
    font-family: "PingFang SC", "Hiragino Sans GB", "Noto Sans SC", -apple-system, sans-serif;
    -webkit-font-smoothing: antialiased;
  }}
  .wrap {{
    width: 1280px;
    height: 400px;
    padding: 44px 56px;
    display: grid;
    grid-template-columns: 1.15fr 0.95fr;
    gap: 44px;
    align-items: center;
  }}
  .kicker {{
    font-family: "SF Mono", "JetBrains Mono", ui-monospace, monospace;
    font-size: 13px;
    letter-spacing: 0.14em;
    color: {soft};
    font-weight: 700;
    margin-bottom: 14px;
  }}
  .kicker span {{ color: {blue}; }}
  h1 {{
    margin: 0 0 16px;
    font-size: 54px;
    line-height: 1.15;
    font-weight: 900;
    letter-spacing: -0.025em;
  }}
  .sub {{
    margin: 0 0 24px;
    font-size: 17px;
    line-height: 1.6;
    color: {muted};
    max-width: 560px;
  }}
  .pills {{
    display: flex;
    gap: 10px;
    flex-wrap: wrap;
  }}
  .pill {{
    padding: 7px 14px;
    border-radius: 999px;
    background: {card_bg};
    border: 1px solid {pill_border};
    font-size: 13.5px;
    color: {muted};
    font-weight: 500;
  }}
  .pill strong {{
    color: {text};
    font-weight: 800;
    margin-right: 2px;
  }}
  .card {{
    background: {card_bg};
    border: 1px solid {card_border};
    border-radius: 18px;
    box-shadow: {shadow};
    padding: 20px 24px 16px;
    height: 300px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }}
  .card-top {{
    display: flex;
    align-items: center;
    gap: 8px;
    padding-bottom: 14px;
    border-bottom: 1px solid {divider};
    font-family: "SF Mono", "JetBrains Mono", ui-monospace, monospace;
    font-size: 13px;
    color: {soft};
    font-weight: 600;
  }}
  .dot {{
    width: 9px;
    height: 9px;
    border-radius: 50%;
    background: #22c55e;
    display: inline-block;
  }}
  .cmd-row {{
    display: flex;
    justify-content: flex-end;
    margin-top: 12px;
  }}
  .cmd {{
    padding: 8px 14px;
    border-radius: 10px;
    background: {pill_bg};
    border: 1px solid {pill_border};
    font-family: "SF Mono", "JetBrains Mono", ui-monospace, monospace;
    font-size: 14px;
    font-weight: 600;
    color: {text};
  }}
  .out-label {{
    font-family: "SF Mono", "JetBrains Mono", ui-monospace, monospace;
    font-size: 11px;
    letter-spacing: 0.1em;
    color: {soft};
    font-weight: 700;
    margin-top: 8px;
  }}
  .out-text {{
    font-size: 14px;
    line-height: 1.5;
    color: {text};
    margin-top: 4px;
    font-weight: 500;
  }}
  .out-text strong {{ color: {blue}; font-weight: 800; }}
  .chart {{
    width: 100%;
    height: 92px;
    margin-top: 6px;
  }}
</style>
</head>
<body>
  <div class="wrap">
    <div>
      <div class="kicker">QUANT · <span>TRADING</span> · MATH · 中文完整版</div>
      <h1>量化交易机器人<br>背后的完整数学</h1>
      <p class="sub">10 个关卡、50 个核心公式。每个公式的直觉含义、实战盈利算例、量化面试考法，配套 148 个已测 Python 函数与 31 个在线试算器。</p>
      <div class="pills">
        <span class="pill"><strong>10</strong> 个关卡</span>
        <span class="pill"><strong>50</strong> 个公式</span>
        <span class="pill"><strong>148</strong> 个函数</span>
        <span class="pill"><strong>205</strong> 项测试通过</span>
      </div>
    </div>
    <div class="card">
      <div>
        <div class="card-top"><span class="dot"></span> python · qtmath</div>
        <div class="cmd-row"><div class="cmd">kelly_fraction(p=0.55, b=1.0)</div></div>
        <div class="out-label">OUTPUT</div>
        <div class="out-text"><strong>0.10</strong> → 满凯利下注 10%，实战推荐半凯利 5%。不同仓位比例对应的长期复利增长率：</div>
      </div>
      <svg class="chart" viewBox="0 0 460 96" fill="none">
        <line x1="176" y1="16" x2="176" y2="92" stroke="{dash}" stroke-width="1.5" stroke-dasharray="4 4"/>
        <path d="M 10 82 C 70 46, 128 18, 176 18 C 232 18, 336 42, 450 90" stroke="{blue}" stroke-width="3.2" stroke-linecap="round"/>
        <circle cx="176" cy="18" r="5.5" fill="{blue}"/>
      </svg>
    </div>
  </div>
</body>
</html>"""


def render_sheet_html(data: dict) -> str:
    roles_html = "".join(
        f"""<div class="role-box">
          <div class="role-title">{html.escape(r['name'])}</div>
          <div class="role-desc">{html.escape(r['desc'])}</div>
        </div>"""
        for r in data["roles"]
    )

    levels_blocks = []
    for idx, lv in enumerate(data["levels"]):
        cards_html = "".join(
            f"""<div class="card">
              <div class="card-head">
                <span class="cid">{html.escape(fm['id'])}</span>
                <span class="cname">{html.escape(fm['name'])}</span>
              </div>
              <div class="cformula">{html.escape(fm['formula'])}</div>
              <div class="crow"><strong>含义</strong> {html.escape(fm['means'])}</div>
              <div class="crow"><strong>实战</strong> {html.escape(fm['pays'])}</div>
              <div class="crow crow-int"><strong>面试</strong> {html.escape(fm['interview'])}</div>
            </div>"""
            for fm in lv["formulas"]
        )
        arrow = '<div class="arrow">↓</div>' if idx < len(data["levels"]) - 1 else ""
        levels_blocks.append(
            f"""<section class="level">
              <div class="level-head">
                <div class="level-left">
                  <span class="lbadge">第 {lv['level']} 关</span>
                  <span class="lname">{html.escape(lv['name'])}</span>
                  <span class="ltag">{html.escape(lv['tagline'])}</span>
                </div>
                <div class="ltools">工具：{html.escape(lv['tools'])}</div>
              </div>
              <div class="grid">{cards_html}</div>
            </section>{arrow}"""
        )

    paths_html = "".join(
        f'<div class="fline"><strong>{html.escape(p["name"])}：</strong>{html.escape(p["summary"])}</div>'
        for p in data["paths"]
    )
    res_html = "".join(
        f'<div class="fline">✓ <strong>{html.escape(r["name"])}</strong> — {html.escape(r["desc"])}</div>'
        for r in data["resources"]
    )

    return f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<style>
  * {{ box-sizing: border-box; }}
  html, body {{
    margin: 0;
    padding: 0;
    width: 1024px;
    background: #0d0d0c;
    color: #f1efe7;
    font-family: "PingFang SC", "Hiragino Sans GB", "Noto Sans SC", -apple-system, sans-serif;
    -webkit-font-smoothing: antialiased;
  }}
  .sheet {{
    width: 1024px;
    padding: 28px 26px 26px;
  }}
  .top {{
    display: flex;
    justify-content: space-between;
    align-items: flex-end;
    gap: 20px;
    margin-bottom: 14px;
  }}
  .hero-mark {{
    display: inline-block;
    background: #f3d363;
    color: #121210;
    font-size: 40px;
    font-weight: 900;
    line-height: 1.14;
    padding: 4px 12px 6px;
    border-radius: 4px;
    margin-bottom: 6px;
    letter-spacing: -0.02em;
  }}
  .hero-sub {{
    font-size: 13.5px;
    color: #b4b0a3;
    margin-top: 6px;
  }}
  .find-box {{
    text-align: right;
    max-width: 245px;
  }}
  .find-title {{
    font-size: 16px;
    font-weight: 800;
    color: #f3d363;
    margin-bottom: 4px;
  }}
  .find-sub {{
    font-size: 11.5px;
    color: #8f8b7e;
    line-height: 1.45;
  }}
  .roles {{
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 10px;
    margin: 16px 0 22px;
  }}
  .role-box {{
    background: #141412;
    border: 1px solid #2c2c27;
    border-radius: 6px;
    padding: 10px 12px;
  }}
  .role-title {{
    font-size: 13px;
    font-weight: 800;
    color: #f3d363;
    margin-bottom: 4px;
  }}
  .role-desc {{
    font-size: 11px;
    color: #a7a396;
    line-height: 1.42;
  }}
  .level-head {{
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    border-bottom: 1px solid #2a2a25;
    padding-bottom: 6px;
    margin-bottom: 10px;
  }}
  .level-left {{
    display: flex;
    align-items: baseline;
    gap: 8px;
  }}
  .lbadge {{
    font-family: "SF Mono", "JetBrains Mono", monospace;
    font-size: 11px;
    font-weight: 800;
    background: #f3d363;
    color: #141412;
    padding: 2px 7px;
    border-radius: 3px;
  }}
  .lname {{
    font-size: 20px;
    font-weight: 900;
    color: #f7f5ee;
  }}
  .ltag {{
    font-size: 12px;
    color: #9e9a8d;
    font-style: italic;
  }}
  .ltools {{
    font-family: "SF Mono", "JetBrains Mono", monospace;
    font-size: 10.5px;
    color: #878377;
  }}
  .grid {{
    display: grid;
    grid-template-columns: repeat(5, minmax(0, 1fr));
    gap: 8px;
  }}
  .card {{
    background: #151513;
    border: 1px solid #2b2b26;
    border-radius: 6px;
    padding: 9px 9px 10px;
    display: flex;
    flex-direction: column;
    gap: 5px;
  }}
  .card-head {{
    display: flex;
    align-items: baseline;
    gap: 5px;
  }}
  .cid {{
    font-family: "SF Mono", "JetBrains Mono", monospace;
    font-size: 10px;
    font-weight: 800;
    background: #23231f;
    color: #d7d3c7;
    padding: 1px 4px;
    border-radius: 3px;
    flex-shrink: 0;
  }}
  .cname {{
    font-size: 12px;
    font-weight: 800;
    color: #f5f3ec;
    line-height: 1.25;
  }}
  .cformula {{
    font-family: "SF Mono", "JetBrains Mono", monospace;
    font-size: 10px;
    line-height: 1.38;
    background: #1d1d1a;
    border: 1px solid #2f2f29;
    border-radius: 4px;
    padding: 6px 6px;
    text-align: center;
    color: #f6f4ed;
    overflow-wrap: anywhere;
  }}
  .crow {{
    font-size: 10.3px;
    line-height: 1.42;
    color: #b4b0a3;
  }}
  .crow strong {{
    color: #edeae0;
    font-weight: 700;
  }}
  .crow-int strong {{
    color: #f3d363;
  }}
  .arrow {{
    text-align: center;
    color: #6b685e;
    font-size: 16px;
    padding: 6px 0 4px;
  }}
  .footer-grid {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 12px;
    margin-top: 20px;
  }}
  .fbox {{
    background: #141412;
    border: 1px solid #3c3622;
    border-radius: 6px;
    padding: 14px 16px;
  }}
  .ftitle {{
    font-size: 15px;
    font-weight: 900;
    color: #f3d363;
    margin-bottom: 8px;
  }}
  .fline {{
    font-size: 11.5px;
    line-height: 1.55;
    color: #c2beb2;
    margin-bottom: 4px;
  }}
  .fline strong {{ color: #f3f1e9; }}
  .foot-note {{
    margin-top: 12px;
    text-align: center;
    font-size: 10.5px;
    color: #777368;
  }}
</style>
</head>
<body>
  <div class="sheet" id="root">
    <div class="top">
      <div>
        <div class="hero-mark">量化交易机器人背后的完整数学体系</div>
        <div class="hero-sub">10 个关卡 · 50 个核心公式 · 每个公式的含义、实战如何赚钱与量化面试考法</div>
      </div>
      <div class="find-box">
        <div class="find-title">找到你的关卡 ↓</div>
        <div class="find-sub">从第 1 关起步，<br>绝大多数交易员卡在第 2 关。</div>
      </div>
    </div>

    <div class="roles">{roles_html}</div>
    {''.join(levels_blocks)}

    <div class="footer-grid">
      <div class="fbox">
        <div class="ftitle">你的学习路径</div>
        {paths_html}
      </div>
      <div class="fbox">
        <div class="ftitle">免费学习资源</div>
        {res_html}
      </div>
    </div>
    <div class="foot-note">Quant Trading Math 中文完整版 · 10 关 50 公式 · 148 个已测 Python 函数 · MIT 开源</div>
  </div>
</body>
</html>"""


def chrome_screenshot(html_text: str, out_png: Path, width: int, height: int) -> None:
    with tempfile.TemporaryDirectory() as profile_dir:
        tmp_path = Path(profile_dir) / "page.html"
        tmp_path.write_text(html_text, encoding="utf-8")
        cmd = [
            CHROME,
            "--headless=new",
            "--disable-gpu",
            "--hide-scrollbars",
            f"--user-data-dir={profile_dir}/profile",
            "--force-device-scale-factor=2",
            f"--window-size={width},{height}",
            f"--screenshot={out_png}",
            tmp_path.as_uri(),
        ]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def measure_sheet_height(html_text: str) -> int:
    """用 Chrome DOM dump 精确测量长图实际高度，避免底部留白或截断。"""
    injected = html_text.replace(
        "</body>",
        "<script>document.title = 'HEIGHT:' + Math.ceil(document.getElementById('root').getBoundingClientRect().height);</script></body>",
    )
    with tempfile.TemporaryDirectory() as profile_dir:
        tmp_path = Path(profile_dir) / "page.html"
        tmp_path.write_text(injected, encoding="utf-8")
        out = subprocess.check_output(
            [
                CHROME,
                "--headless=new",
                "--disable-gpu",
                f"--user-data-dir={profile_dir}/profile",
                "--window-size=1024,6000",
                "--dump-dom",
                tmp_path.as_uri(),
            ],
            stderr=subprocess.DEVNULL,
            text=True,
        )
        import re
        m = re.search(r"<title>HEIGHT:(\d+)</title>", out)
        return int(m.group(1)) if m else 4200


def main() -> None:
    data = json.loads(CONTENT_PATH.read_text(encoding="utf-8"))

    chrome_screenshot(render_banner_html("light"), ASSETS_DIR / "banner-light.png", 1280, 400)
    print("已生成 assets/banner-light.png")

    chrome_screenshot(render_banner_html("dark"), ASSETS_DIR / "banner-dark.png", 1280, 400)
    print("已生成 assets/banner-dark.png")

    sheet_html = render_sheet_html(data)
    h = measure_sheet_height(sheet_html)
    print(f"测得中文长图逻辑高度：{h}px（2x 导出为 2048×{h * 2}px）")
    chrome_screenshot(sheet_html, ASSETS_DIR / "quant-math-sheet.png", 1024, h)
    print("已生成 assets/quant-math-sheet.png")


if __name__ == "__main__":
    main()
