# -*- coding: utf-8 -*-
"""最小の動作確認（2026-09-21）。SDK が、あなたのPCの Claude Code のログインで動くかを見る。
ツールは使わせない・1往復だけ・結果と費用の推定だけを出す。"""
import asyncio
import sys

sys.stdout.reconfigure(encoding="utf-8")
from claude_agent_sdk import ClaudeAgentOptions, query  # noqa: E402


async def main():
    opts = ClaudeAgentOptions(max_turns=1, allowed_tools=[])
    async for msg in query(prompt="「動作確認OK」とだけ返してください。", options=opts):
        kind = type(msg).__name__
        if kind == "ResultMessage":
            print("結果:", getattr(msg, "result", None))
            print("費用の推定(USD):", getattr(msg, "total_cost_usd", None))
            print("エラーか:", getattr(msg, "is_error", None))


asyncio.run(main())
