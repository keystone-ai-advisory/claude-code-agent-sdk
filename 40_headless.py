# -*- coding: utf-8 -*-
"""4-1 claude -p と出力形式の使い分け（SDK を使わず、コマンド1行で回す形）。

  ① text  … 人が読む。後工程には渡しにくい
  ② json  … 1回で全部返る。費用・往復・エラーの有無が取れる。後工程に渡すならこれ
  ③ 設定の読み込みを止める（--setting-sources ""）と、文脈がどれだけ減るか
確かめ方: 返ってきた JSON の項目と、文脈の量（usage）。
"""
import json
import subprocess
import sys

from common import workdir

sys.stdout.reconfigure(encoding="utf-8")
W = workdir("40_headless")
(W / "memo.txt").write_text("会議は10月3日の14時から。場所は第2会議室。", encoding="utf-8")
PROMPT = "memo.txt を読んで、会議の日付と場所を1行で答えてください。"
BASE = ["claude", "-p", PROMPT, "--model", "sonnet", "--tools", "Read", "--allowedTools", "Read",
        "--max-turns", "3", "--max-budget-usd", "0.30"]


def cli(extra):
    r = subprocess.run(BASE + extra, cwd=W, capture_output=True, text=True, encoding="utf-8",
                       errors="replace", timeout=300, shell=(sys.platform == "win32"))
    return r.returncode, r.stdout


def ctx(u):
    return sum((u or {}).get(k) or 0 for k in ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens"))


print("■ ① text")
code, out = cli(["--output-format", "text"])
print(f"  終了コード {code} / 出力: {out.strip()[:80]}")

print("■ ② json（既定の設定読み込み）")
code, out = cli(["--output-format", "json"])
d = json.loads(out)
print(f"  終了コード {code} / 項目: {sorted(d)[:14]}")
print(f"  結果: {d.get('result', '').strip()[:60]} / 費用 {d.get('total_cost_usd')} / 往復 {d.get('num_turns')} "
      f"/ エラー {d.get('is_error')} / 文脈 {ctx(d.get('usage')):,}")

print("■ ③ json（設定を読み込まない）")
code, out = cli(["--output-format", "json", "--setting-sources", ""])
d2 = json.loads(out)
print(f"  結果: {d2.get('result', '').strip()[:60]} / 費用 {d2.get('total_cost_usd')} / 文脈 {ctx(d2.get('usage')):,}")
