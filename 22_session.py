# -*- coding: utf-8 -*-
"""2-3 セッションの継続と分岐。

確かめること:
  ① resume で、前の会話の続きから再開できる
  ② fork_session=True で、元の会話を残したまま別の枝を試せる（セッションIDが変わる）
"""
import asyncio

from common import options, run, workdir

W = workdir("22_session")


async def main():
    print("■ 1回目：数字を覚えさせる")
    a = await run("数字の7を覚えておいてください。返事は「覚えました」だけで。", options(W, max_turns=1))
    sid = a["session_id"]

    print("■ 2回目：同じセッションを再開（resume）")
    b = await run("覚えた数字に5を足すといくつ？ 数字だけ答えて。", options(W, max_turns=1, resume=sid))

    print("■ 3回目：元の会話から枝分かれ（fork_session）")
    c = await run("覚えた数字を2倍するといくつ？ 数字だけ答えて。",
                  options(W, max_turns=1, resume=sid, fork_session=True))

    print(f"  判定: 再開で続きを覚えていた={('12' in (b['result'] or ''))} / "
          f"分岐も続きを覚えていた={('14' in (c['result'] or ''))} / "
          f"分岐でセッションIDが変わった={c['session_id'] != sid}")


asyncio.run(main())
