# -*- coding: utf-8 -*-
"""設定の読み込みで、振る舞いと費用がどう変わるか（2026-09-21）。
同じ依頼を「既定」と「setting_sources=[]（何も読み込まない）」で1回ずつ投げて比べる。
ツールは使わせない・1往復だけ。講座 1章・5章の実測材料。"""
import asyncio
import dataclasses
import sys

sys.stdout.reconfigure(encoding="utf-8")
from claude_agent_sdk import ClaudeAgentOptions, query  # noqa: E402

PROMPT = "「動作確認OK」とだけ返してください。"

default_ss = next(f.default for f in dataclasses.fields(ClaudeAgentOptions) if f.name == "setting_sources")
print("setting_sources の既定値:", default_ss)


async def run(label, **kw):
    opts = ClaudeAgentOptions(max_turns=1, allowed_tools=[], **kw)
    async for msg in query(prompt=PROMPT, options=opts):
        if type(msg).__name__ == "ResultMessage":
            u = getattr(msg, "usage", None) or {}
            print(f"■ {label}")
            print("  返事:", (getattr(msg, "result", "") or "").replace("\n", " ／ ")[:120])
            print("  費用の推定(USD):", getattr(msg, "total_cost_usd", None))
            print("  入力トークン:", u.get("input_tokens"), " キャッシュ書込:", u.get("cache_creation_input_tokens"),
                  " キャッシュ読込:", u.get("cache_read_input_tokens"))


async def main():
    await run("既定のまま")
    await run("設定を読み込まない（setting_sources=[]）", setting_sources=[])


asyncio.run(main())
