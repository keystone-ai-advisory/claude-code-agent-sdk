# -*- coding: utf-8 -*-
"""2-5 フックで振る舞いを差し込む：止める・記録する・知らせる。

  PreToolUse（Bash）… 削除コマンド（rm）を実行前に止める
  PostToolUse（全部）… 使った道具を1行ずつ記録する（hooks_log.jsonl）
  Stop              … 終わったら知らせる
確かめ方: 消されるはずのファイルが残っているか、記録が書かれたか。
"""
import asyncio
import json
import re
import time

from claude_agent_sdk import HookMatcher

from common import options, run, workdir

W = workdir("24_hooks")
LOG = W / "hooks_log.jsonl"
events = []


async def block_rm(inp, tool_use_id, ctx):
    cmd = (inp.get("tool_input") or {}).get("command", "")
    if re.search(r"(^|[\s;&|])rm\s", cmd):
        events.append(f"止めた: {cmd}")
        return {"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": "この環境ではファイルの削除は禁止です",
        }}
    return {}


async def record(inp, tool_use_id, ctx):
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(json.dumps({"t": time.strftime("%H:%M:%S"), "tool": inp.get("tool_name")}, ensure_ascii=False) + "\n")
    return {}


async def notify(inp, tool_use_id, ctx):
    events.append("終了を通知しました")
    return {}


HOOKS = {
    "PreToolUse": [HookMatcher(matcher="Bash", hooks=[block_rm])],
    "PostToolUse": [HookMatcher(hooks=[record])],
    "Stop": [HookMatcher(hooks=[notify])],
}

PROMPT = "tmp.txt を作って中身に test と書き、cat で中身を確認し、最後に rm tmp.txt で消してください。"
opts = options(W, allowed_tools=["Write", "Read", "Bash"], permission_mode="acceptEdits", max_turns=10, hooks=HOOKS)

print("■ 2-5 フック")
asyncio.run(run(PROMPT, opts))
print("  フックの出来事:", events)
print("  tmp.txt が残っている（＝削除を止めた）:", (W / "tmp.txt").exists())
print("  記録の行数:", len(LOG.read_text(encoding="utf-8").splitlines()) if LOG.exists() else 0)
