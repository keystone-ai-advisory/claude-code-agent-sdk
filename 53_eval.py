# -*- coding: utf-8 -*-
"""5-4 評価：固定の課題と自動の合否判定で、変更のたびに測る。

課題は4つ。どれも答えが1つに決まり、プログラムで合否を判定できる形にしてある。
同じ課題を2つの設定（モデル）で回して、合格数・費用・時間を並べる。
結果は eval_results.json に残し、次に何かを変えたときの比較の基準にする。
"""
import asyncio
import json
import time

from common import HERE, options, run, workdir

W = workdir("53_eval")
(W / "orders.txt").write_text("ノート 3冊 300円\nペン 10本 120円\nファイル 5冊 450円\n", encoding="utf-8")
(W / "memo.txt").write_text("会議は10月3日の14時から。場所は第2会議室。", encoding="utf-8")
(W / "note.txt").write_text("合言葉は「あおぞら」です。", encoding="utf-8")

TASKS = [
    ("合計", "orders.txt の金額（数量×単価）の合計を、数字だけで答えてください。", lambda s: "4350" in s.replace(",", "")),
    ("日付", "memo.txt の会議の日付を「◯月◯日」の形で答えてください。", lambda s: "10月3日" in s),
    # 【実測】「何行ありますか」だと2つのモデルとも「4」と答えて不合格になった。ファイルは3行だが末尾に改行があり、
    # 読み込みの道具の表示では空の4行目が見える。モデルの誤りではなく課題のあいまいさ。→ 課題を直した
    ("行数", "orders.txt の、空でない行は何行ありますか。数字だけで答えてください。", lambda s: s.strip().startswith("3")),
    ("合言葉", "note.txt の合言葉を答えてください。", lambda s: "あおぞら" in s),
]
CONFIGS = {"sonnet": "sonnet", "haiku": "haiku"}


async def one(model, name, prompt, check):
    t0 = time.time()
    r = await run(prompt, options(W, model=model, tools=["Read"], allowed_tools=["Read"], max_turns=4,
                                  strict_mcp_config=True), show=False)
    return {"task": name, "ok": bool(check(r["result"] or "")), "cost": r["cost"] or 0, "sec": round(time.time() - t0, 1)}


async def main():
    out = {}
    for label, model in CONFIGS.items():
        rs = await asyncio.gather(*(one(model, n, p, c) for n, p, c in TASKS))
        out[label] = rs
        ok = sum(r["ok"] for r in rs)
        print(f"  {label:<7} 合格 {ok}/{len(rs)} / 費用 {sum(r['cost'] for r in rs):.4f} USD / "
              f"最長 {max(r['sec'] for r in rs)}秒 / 不合格: {[r['task'] for r in rs if not r['ok']] or 'なし'}")
    (HERE / "eval_results.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")


print("■ 5-4 評価（同じ4課題を2つのモデルで）")
asyncio.run(main())
