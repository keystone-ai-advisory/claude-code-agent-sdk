# -*- coding: utf-8 -*-
"""5-1 コストを測って上限を作る。

  ① 1回あたりの上限（max_budget_usd）… 超えたら止まる。ただし「超えた時点で」止まるので少し超える
  ② 1日あたりの上限 … 自分で台帳を持ち、残りが1回分の上限を下回ったら始めない
  ③ 測る … ResultMessage.total_cost_usd はクライアント側の推定。サブスクのログインなら請求ではなく利用枠の消費
確かめ方: ①が止まるか・いくらで止まったか、②が始めずに断るか。
"""
import asyncio
import datetime as dt
import json

from common import options, run, workdir

W = workdir("50_cost")
(W / "data.txt").write_text("\n".join(f"{i}行目: 数値 {i * 7}" for i in range(1, 41)), encoding="utf-8")
LEDGER = W / "ledger.json"
DAILY_CAP, PER_RUN_CAP = 1.00, 0.20


def spent_today():
    d = json.loads(LEDGER.read_text(encoding="utf-8")) if LEDGER.exists() else {}
    return d.get(dt.date.today().isoformat(), 0.0)


def add(cost):
    d = json.loads(LEDGER.read_text(encoding="utf-8")) if LEDGER.exists() else {}
    k = dt.date.today().isoformat()
    d[k] = round(d.get(k, 0.0) + (cost or 0.0), 6)
    LEDGER.write_text(json.dumps(d), encoding="utf-8")


async def guarded(prompt, **kw):
    left = DAILY_CAP - spent_today()
    if left < PER_RUN_CAP:
        print(f"  今日の残り {left:.3f} USD < 1回の上限 {PER_RUN_CAP} → 始めません")
        return None
    r = await run(prompt, options(W, max_budget_usd=PER_RUN_CAP, **kw), show=False)
    add(r["cost"])
    return r


async def main():
    print("■ ① 1回あたりの上限：0.01 USD で止まるか")
    r = await run("data.txt を読んで、数値の合計を計算してください。",
                  options(W, tools=["Read"], allowed_tools=["Read"], max_turns=6, max_budget_usd=0.01), show=False)
    print(f"  止まった={r['is_error']} / 種類={r['subtype'][:60]} / 実際の推定費用={r['cost']}")

    print("■ ② 1日あたりの上限（台帳）")
    r2 = await guarded("data.txt の1行目だけを答えてください。", tools=["Read"], allowed_tools=["Read"], max_turns=3)
    print(f"  1回目: 完了={r2 and not r2['is_error']} / 費用 {r2 and r2['cost']} / 今日の合計 {spent_today():.4f}")
    add(0.95)          # 今日はもう使い込んだ、という状況を作る
    r3 = await guarded("data.txt の2行目だけを答えてください。", tools=["Read"], allowed_tools=["Read"], max_turns=3)
    print(f"  2回目: 実行した={r3 is not None} / 今日の合計 {spent_today():.4f}")


asyncio.run(main())
