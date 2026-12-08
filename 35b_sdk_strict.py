# -*- coding: utf-8 -*-
"""5-1 補足：SDK でも、MCP を渡したものだけにすると文脈が減るか（40b と同じ比較を SDK で）。"""
import asyncio

from common import options, run, workdir

W = workdir("35b_sdk_strict")


async def main():
    for label, kw in (("設定なし", {}), ("設定なし＋strict_mcp_config", {"strict_mcp_config": True})):
        r = await run("「OK」とだけ返してください。", options(W, tools=[], max_turns=1, **kw), show=False)
        print(f"  {label:<26} 文脈 {r['ctx_tokens']:>7,} / 費用 {r['cost']} / 返事 {(r['result'] or '').strip()[:10]}")


asyncio.run(main())
