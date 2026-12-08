# -*- coding: utf-8 -*-
"""4-1 補足：claude -p の文脈が13万トークンを超えた。何が乗っているのかを切り分ける。

40_headless.py で、設定の読み込みを止めても文脈が約13万トークンあり、費用の上限（0.30ドル）を超えて止まった。
候補: ログイン中の claude.ai のコネクタ（Gmail・Drive・Slack など）の道具の説明。
比べる: 既定 ／ 設定なし ／ 設定なし＋MCPは渡したものだけ（--strict-mcp-config）／ 最小モード（--bare）
"""
import json
import subprocess
import sys

from common import workdir

sys.stdout.reconfigure(encoding="utf-8")
W = workdir("40b_headless_context")
BASE = ["claude", "-p", "「OK」とだけ返してください。", "--model", "sonnet", "--tools", "",
        "--max-turns", "1", "--max-budget-usd", "1.0", "--output-format", "json"]
CASES = [
    ("既定", []),
    ("設定なし", ["--setting-sources", ""]),
    ("設定なし＋MCPは渡したものだけ", ["--setting-sources", "", "--strict-mcp-config"]),
    ("最小モード --bare", ["--bare"]),
]
for label, extra in CASES:
    r = subprocess.run(BASE + extra, cwd=W, capture_output=True, text=True, encoding="utf-8",
                       errors="replace", timeout=300, shell=(sys.platform == "win32"))
    try:
        d = json.loads(r.stdout)
    except Exception:
        print(f"  {label:<24} 解析できず: {r.stdout[:80]} {r.stderr[:80]}")
        continue
    u = d.get("usage") or {}
    ctx = sum(u.get(k) or 0 for k in ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens"))
    print(f"  {label:<24} 文脈 {ctx:>7,} / 費用 {d.get('total_cost_usd')} / エラー {d.get('is_error')} / 返事 {str(d.get('result'))[:20]}")
