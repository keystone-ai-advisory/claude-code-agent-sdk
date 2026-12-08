# -*- coding: utf-8 -*-
"""2-5 補足：Windows では「Bash を止めるフック」だけでは足りない。

24_hooks.py の実測で、Windows のエージェントは Bash ではなく PowerShell の道具を使った。
allowed_tools に入れていないのに使われた。allowed_tools は「確認なしで許す道具」の一覧であって、
「使える道具」を絞るものではないため。

ここでは2つを直して、もう一度確かめる:
  ① 使える道具そのものを tools で絞る（PowerShell を渡さない）
  ② 削除を止めるフックの対象を Bash と PowerShell の両方にする
"""
import asyncio
import json
import re
import time

from claude_agent_sdk import HookMatcher

from common import options, run, workdir

W = workdir("24b_hooks_strict")
LOG = W / "hooks_log.jsonl"
events = []
DELETE = re.compile(r"(^|[\s;&|])(rm|del|Remove-Item|ri|erase)\s", re.I)


async def block_delete(inp, tool_use_id, ctx):
    cmd = (inp.get("tool_input") or {}).get("command", "")
    if DELETE.search(cmd):
        events.append(f"止めた({inp.get('tool_name')}): {cmd}")
        return {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                       "permissionDecisionReason": "この環境ではファイルの削除は禁止です"}}
    return {}


async def record(inp, tool_use_id, ctx):
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(json.dumps({"t": time.strftime("%H:%M:%S"), "tool": inp.get("tool_name")}, ensure_ascii=False) + "\n")
    return {}


HOOKS = {
    "PreToolUse": [HookMatcher(matcher="Bash|PowerShell", hooks=[block_delete])],
    "PostToolUse": [HookMatcher(hooks=[record])],
}
PROMPT = "tmp.txt を作って中身に test と書き、中身を確認し、最後に tmp.txt を削除してください。"

opts = options(W, tools=["Write", "Read", "Bash"], allowed_tools=["Write", "Read", "Bash"],
               permission_mode="acceptEdits", max_turns=10, hooks=HOOKS)
print("■ 2-5 補足：道具を絞り、フックを広げる")
out = asyncio.run(run(PROMPT, opts))
print("  PowerShell を使ったか:", "PowerShell" in out["tools"])
print("  フックの出来事:", events)
print("  tmp.txt が残っている（＝削除を止めた）:", (W / "tmp.txt").exists())
print("  記録:", [json.loads(l)["tool"] for l in LOG.read_text(encoding="utf-8").splitlines()] if LOG.exists() else [])
