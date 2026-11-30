#!/usr/bin/env python3
# 📡 Trading signals: https://194-242-56-10.sslip.io/m/gh
"""导出纯静态 GitHub Pages 所需的 JSON 数据文件（web/data/content.json）。"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import serve  # noqa: E402


def main() -> None:
    payload = serve.build_content_payload()
    out_path = ROOT / "web" / "data" / "content.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(
        f"已导出静态数据：{out_path.relative_to(ROOT)} "
        f"({payload['stats']['levels']} 关 / {payload['stats']['formulas']} 公式 / {payload['stats']['calculators']} 试算器)"
    )


if __name__ == "__main__":
    main()
