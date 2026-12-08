# -*- coding: utf-8 -*-
"""5-5 監視とログ：何を残し、何を合図に止めるか。

フックで、道具の実行前後・失敗・終了を1行ずつ JSONL に残す（あとから追える）。
終わったら結果（費用・止められた操作・失敗）を見て、決めた合図に当たれば「通知」を出す。
わざと「書き込みを許していない」状態にして、止められた操作が記録・通知されるかを確かめる。
"""
import asyncio
import json
import time

from claude_agent_sdk import HookMatcher, ResultMessage, query

from common import options, workdir

W = workdir("54_monitor")
(W / "memo.txt").write_text("売上は前月比で12%増えた。", encoding="utf-8")
LOG = W / "agent_log.jsonl"


def log(kind, **kw):
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(json.dumps({"t": time.strftime("%H:%M:%S"), "kind": kind, **kw}, ensure_ascii=False) + "\n")


async def pre(inp, tid, ctx):
    log("実行前", tool=inp.get("tool_name"), agent=inp.get("agent_id", "親"))
    return {}


async def post(inp, tid, ctx):
    log("実行後", tool=inp.get("tool_name"))
    return {}


async def fail(inp, tid, ctx):
    log("失敗", tool=inp.get("tool_name"), error=str(inp.get("error", ""))[:80])
    return {}


async def stop(inp, tid, ctx):
    log("終了")
    return {}


HOOKS = {"PreToolUse": [HookMatcher(hooks=[pre])], "PostToolUse": [HookMatcher(hooks=[post])],
         "PostToolUseFailure": [HookMatcher(hooks=[fail])], "Stop": [HookMatcher(hooks=[stop])]}
RULES = {"費用が0.10ドルを超えた": lambda r: (r.total_cost_usd or 0) > 0.10,
         "止められた操作がある": lambda r: bool(r.permission_denials),
         "エラーで終わった": lambda r: r.is_error}


async def main():
    o = options(W, tools=["Read", "Write"], allowed_tools=["Read"], permission_mode="default",
                max_turns=5, strict_mcp_config=True, hooks=HOOKS)
    res = None
    async for m in query(prompt="memo.txt を読んで、要点を report.md に書いてください。", options=o):
        if isinstance(m, ResultMessage):
            res = m
    log("結果", cost=res.total_cost_usd, denials=len(res.permission_denials or []), error=res.is_error)
    print("■ 5-5 記録（agent_log.jsonl）")
    for line in LOG.read_text(encoding="utf-8").splitlines():
        print("  ", line[:110])
    hits = [k for k, f in RULES.items() if f(res)]
    print("■ 合図の判定:", hits or "なし")
    for h in hits:
        print(f"  【通知】{h}")


asyncio.run(main())
