# -*- coding: utf-8 -*-
"""5-4 補足：両方のモデルが落ちた「行数」の課題で、実際に何と答えたかを見る。"""
import asyncio

from common import options, run, workdir

W = workdir("53_eval", fresh=False)


async def main():
    for m in ("sonnet", "haiku"):
        r = await run("orders.txt は何行ありますか。数字だけで答えてください。",
                      options(W, model=m, tools=["Read"], allowed_tools=["Read"], max_turns=4, strict_mcp_config=True), show=False)
        print(f"  {m}: 答え「{(r['result'] or '').strip()[:40]}」")
    raw = (W / "orders.txt").read_bytes()
    print(f"  ファイルの実際: 改行 {raw.count(b'\n')}個 / 行として数えると {len(raw.decode('utf-8').splitlines())}行")


asyncio.run(main())
