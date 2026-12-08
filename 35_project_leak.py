# -*- coding: utf-8 -*-
"""1-2・5-5 補足：setting_sources ごとに、何がどれだけ読み込まれるか。

実測1で、既定（None）だと個人設定が読み込まれ、文脈が約8.3万トークンになった。
ここでは読み込む設定の組み合わせごとに、文脈の量を測って比べる。
見た目（個人設定にある ⏳ の1行が付くか）は指示の強さで出たり出なかったりするので、
文脈の量（トークン数）を判定に使う。

あわせて、ホームフォルダの下とホームの外で "project" の読み込み量が変わるかを見る
（個人設定 ~/.claude/CLAUDE.md は「ホームの .claude/CLAUDE.md」でもあるため）。
"""
import asyncio
import shutil
from pathlib import Path

from common import options, run, workdir

inside = workdir("35_inside_home")
outside = Path(r"C:\cc_sdk_outside_home")
outside.mkdir(exist_ok=True)

CASES = [
    ("何も読まない", inside, []),
    ("project（ホームの下）", inside, ["project"]),
    ("project（ホームの外）", outside, ["project"]),
    ("user", inside, ["user"]),
    ("既定（None）", inside, None),
]


async def main():
    for label, w, ss in CASES:
        r = await run("「動作確認OK」とだけ返してください。", options(w, setting_sources=ss, max_turns=1), show=False)
        text = " ".join((r["result"] or "").split())
        print(f"  {label:<18} 文脈 {r['ctx_tokens']:>7,} トークン / ⏳={'⏳' in text} / 返事「{text[:30]}」")


try:
    asyncio.run(main())
finally:
    shutil.rmtree(outside, ignore_errors=True)
