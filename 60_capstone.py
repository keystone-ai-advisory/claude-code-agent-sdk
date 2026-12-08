# -*- coding: utf-8 -*-
"""6-1 総仕上げ：調査→実装→レビューのチームを、毎晩の自動実行の形で1本通す。

ここまでの部品を全部つなぐ:
  ・設定の固定      … setting_sources=[]・strict_mcp_config=True（実測1・5・7）
  ・チーム          … researcher／implementer／reviewer。親は指揮だけ（実測4）
  ・安全            … 使える道具を絞る／削除コマンドを Bash と PowerShell の両方で止める（実測3）
  ・費用            … 1回の上限＋1日の台帳（実測8）
  ・バッチ          … ロック・進捗ファイル・失敗で止まる（4-3）
  ・結果の受け取り  … レビュー役の判定を決めた型（JSON）で返させる（4-4）
  ・評価            … レビュー役の判定を信じ切らず、こちらのテストでも確かめる（5-4）
  ・監視            … JSONL の記録と通知の合図（5-5）
仕事: 2つのファイルのバグ（平均の割り算・単語数の数え方）を、1件ずつチームに直させる。
"""
import asyncio
import datetime as dt
import importlib.util
import json
import os
import re
import sys
import time

from claude_agent_sdk import AgentDefinition, HookMatcher, ResultError, ResultMessage, query

from common import MODEL, workdir

W = workdir("60_capstone")
(W / "calc.py").write_text("def average(nums):\n    return sum(nums) / (len(nums) - 1)\n", encoding="utf-8")
(W / "text_utils.py").write_text("def count_words(s):\n    return len(s.split(' '))\n", encoding="utf-8")
JOBS = {
    "calc.py": ("average の結果が正しくない", lambda m: m.average([2, 4, 6]) == 4),
    "text_utils.py": ("count_words が連続した空白で数を間違える", lambda m: m.count_words("a  b   c") == 3),
}
LOCK, STATE, LEDGER, LOG = W / "nightly.lock", W / "state.json", W / "ledger.json", W / "agent_log.jsonl"
DAILY_CAP, PER_RUN_CAP = 3.00, 1.00

TEAM = {
    "researcher": AgentDefinition(description="原因を突き止める調査役。変更しない。",
                                  prompt="コードを読み、不具合の原因と直し方を短く報告する。ファイルは変更しない。",
                                  tools=["Read", "Grep", "Glob"]),
    "implementer": AgentDefinition(description="指示どおりに最小限の修正をする実装役。",
                                   prompt="指示された修正だけを最小限の変更で行う。", tools=["Read", "Edit"]),
    "reviewer": AgentDefinition(description="修正を確かめて合格か不合格かを判定するレビュー役。変更しない。",
                                prompt="修正後のコードを読み、正しければ合格、誤りがあれば不合格と理由を返す。",
                                tools=["Read", "Grep"]),
}
VERDICT = {"type": "object", "properties": {"verdict": {"type": "string", "enum": ["合格", "不合格"]},
                                            "reason": {"type": "string"}}, "required": ["verdict", "reason"]}
DELETE = re.compile(r"(^|[\s;&|])(rm|del|Remove-Item|ri|erase)\s", re.I)


def log(kind, **kw):
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(json.dumps({"t": time.strftime("%H:%M:%S"), "kind": kind, **kw}, ensure_ascii=False) + "\n")


async def guard(inp, tid, ctx):
    name, ti = inp.get("tool_name"), inp.get("tool_input") or {}
    log("実行前", tool=name, agent=inp.get("agent_type") or "親")
    if not inp.get("agent_id") and name in ("Edit", "Write"):
        return {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                       "permissionDecisionReason": "親は指揮だけ。編集は implementer に任せる"}}
    if name in ("Bash", "PowerShell") and DELETE.search(ti.get("command", "")):
        return {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                       "permissionDecisionReason": "削除は禁止"}}
    return {}


def ledger(add=0.0):
    d = json.loads(LEDGER.read_text(encoding="utf-8")) if LEDGER.exists() else {}
    k = dt.date.today().isoformat()
    d[k] = round(d.get(k, 0.0) + add, 6)
    LEDGER.write_text(json.dumps(d), encoding="utf-8")
    return d[k]


def test(fname, check):
    spec = importlib.util.spec_from_file_location(fname[:-3], W / fname)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    try:
        return bool(check(m))
    except Exception:
        return False


async def fix(fname, symptom):
    opts_kw = dict(setting_sources=[], strict_mcp_config=True, model=MODEL, cwd=str(W), agents=TEAM,
                   tools=["Agent", "Read", "Edit", "Grep", "Glob"], allowed_tools=["Agent", "Read", "Edit", "Grep", "Glob"],
                   permission_mode="acceptEdits", max_turns=15, max_budget_usd=PER_RUN_CAP,
                   output_format={"type": "json_schema", "schema": VERDICT},
                   hooks={"PreToolUse": [HookMatcher(hooks=[guard])]})
    from claude_agent_sdk import ClaudeAgentOptions
    prompt = (f"{fname} の不具合（{symptom}）を直してください。researcher に原因を調べさせ、implementer に直させ、"
              "reviewer に判定させてください。最後に reviewer の判定を返してください。")
    res = None
    try:
        async for m in query(prompt=prompt, options=ClaudeAgentOptions(**opts_kw)):
            if isinstance(m, ResultMessage):
                res = m
    except ResultError as e:
        return {"error": str(e)[:80], "cost": 0.0}
    return {"verdict": (res.structured_output or {}).get("verdict"), "reason": (res.structured_output or {}).get("reason", "")[:60],
            "cost": res.total_cost_usd or 0.0, "denials": len(res.permission_denials or [])}


async def main():
    if LOCK.exists():
        print("実行中のためやめます")
        return 2
    LOCK.write_text(str(os.getpid()))
    try:
        state = json.loads(STATE.read_text(encoding="utf-8")) if STATE.exists() else {}
        for fname, (symptom, check) in JOBS.items():
            if state.get(fname) == "完了":
                continue
            if DAILY_CAP - ledger() < PER_RUN_CAP:
                print("今日の予算が足りないため止めます")
                return 3
            r = await fix(fname, symptom)
            ledger(r["cost"])
            passed = test(fname, check)          # レビュー役の判定を信じ切らず、こちらのテストで確かめる
            log("結果", file=fname, **r, test=passed)
            print(f"  {fname}: レビュー役={r.get('verdict')} / こちらのテスト={'合格' if passed else '不合格'} / "
                  f"費用 {r['cost']:.3f} USD / 止めた操作 {r.get('denials', 0)} / {r.get('reason') or r.get('error', '')}")
            if not passed:
                print("  → テスト不合格のため、ここで止めます（翌晩に続きから）")
                return 1
            state[fname] = "完了"
            STATE.write_text(json.dumps(state, ensure_ascii=False), encoding="utf-8")
        print(f"  全件完了 / 今日の費用の合計 {ledger():.3f} USD")
        return 0
    finally:
        LOCK.unlink(missing_ok=True)


print("■ 6-1 総仕上げ：チームを毎晩の自動実行の形で回す")
code = asyncio.run(main())
print("  終了コード", code)
sys.exit(code)
