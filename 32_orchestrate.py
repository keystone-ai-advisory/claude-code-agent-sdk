# -*- coding: utf-8 -*-
"""3-3 SDK から指揮する：並べて配る・前の結果を次につなぐ・失敗した分だけやり直す。

エージェント自身に任せるのではなく、Python 側で仕事の流れを決める型。
  ① 並べる  … 3つの資料を、3つのエージェントに同時に要約させる（asyncio.gather）
  ② つなぐ  … 3つの要約を、次のエージェントに渡して1枚にまとめさせる
  ③ やり直す … わざと往復の上限を1にした仕事を失敗させ、その分だけ上限を上げてやり直す
確かめ方: 所要時間（並べた効果）、失敗の種類（subtype）、最終成果物の有無。
"""
import asyncio
import time

from common import options, run, workdir

W = workdir("32_orchestrate")
DOCS = {
    "a.txt": "A社は9月に新製品を発表した。価格は前モデルより1割安い。",
    "b.txt": "B社は9月に工場を増設した。生産量は2割増える見込み。",
    "c.txt": "C社は9月に海外展開を始めた。最初の進出先はタイ。",
}
for n, t in DOCS.items():
    (W / n).write_text(t, encoding="utf-8")


async def summarize(name, turns=4):
    t0 = time.time()
    o = options(W, tools=["Read"], allowed_tools=["Read"], max_turns=turns)
    r = await run(f"{name} を読んで、内容を20字以内で要約してください。要約だけを返して。", o, show=False)
    r["sec"] = round(time.time() - t0, 1)
    r["name"] = name
    return r


async def main():
    print("■ ① 並べて配る")
    t0 = time.time()
    rs = await asyncio.gather(*(summarize(n) for n in DOCS))
    wall = round(time.time() - t0, 1)
    for r in rs:
        print(f"  {r['name']}: {r['sec']}秒 / {(r['result'] or '').strip()[:30]} / {r['subtype']}")
    print(f"  個別の合計 {round(sum(r['sec'] for r in rs), 1)}秒 → 並べた実時間 {wall}秒")

    print("■ ② つなぐ")
    joined = "\n".join(f"- {r['name']}: {(r['result'] or '').strip()}" for r in rs)
    o = options(W, tools=["Write"], allowed_tools=["Write"], permission_mode="acceptEdits", max_turns=4)
    await run(f"次の3つの要約を、report.md に「9月の各社の動き」という見出しの箇条書きでまとめてください。\n{joined}", o)
    print("  report.md:", (W / "report.md").exists())

    print("■ ③ 失敗した分だけやり直す")
    bad = await summarize("a.txt", turns=1)          # 道具を使う前に上限に達して失敗する
    print(f"  1回目: {bad['subtype']} / エラー {bad['is_error']}")
    if bad["is_error"] or bad["subtype"] != "success":
        again = await summarize("a.txt", turns=4)
        print(f"  やり直し: {again['subtype']} / {(again['result'] or '').strip()[:30]}")


asyncio.run(main())
