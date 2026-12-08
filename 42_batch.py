# -*- coding: utf-8 -*-
"""4-3 夜間バッチの設計：失敗したら止まる・途中から再開できる・二重に走らせない。

  ・ロックファイル … 既に走っていたら始めない（二重起動の防止）
  ・進捗ファイル   … 終わった仕事を記録し、次回は続きから始める
  ・失敗したら止まる … 1件失敗したら、その先に進まず非ゼロで終わる（黙って進まない）
確かめ方: 1回目は2件目でわざと失敗させて止め、2回目で2件目から再開して最後まで終わるか。
"""
import asyncio
import json
import os
import sys

from common import options, run, workdir

W = workdir("42_batch")
for n, t in {"1.txt": "りんごは赤い。", "2.txt": "空は青い。", "3.txt": "草は緑。"}.items():
    (W / n).write_text(t, encoding="utf-8")
LOCK, STATE = W / "batch.lock", W / "batch_state.json"
JOBS = ["1.txt", "2.txt", "3.txt"]


async def batch(fail_on=None):
    if LOCK.exists():
        print("  既に実行中のためやめます（ロックあり）")
        return 2
    LOCK.write_text(str(os.getpid()))
    try:
        done = json.loads(STATE.read_text(encoding="utf-8")) if STATE.exists() else {}
        for job in JOBS:
            if job in done:
                print(f"  {job}: 前回までに完了済み（とばす）")
                continue
            turns = 1 if job == fail_on else 4       # わざと失敗させる仕事は往復上限を1にする
            r = await run(f"{job} を読んで、書かれている色を1語で答えて。", options(W, tools=["Read"],
                          allowed_tools=["Read"], max_turns=turns), show=False)
            if r["is_error"] or r["subtype"] != "success":
                print(f"  {job}: 失敗（{r['subtype'][:40]}）→ ここで止めます")
                return 1
            done[job] = (r["result"] or "").strip()
            STATE.write_text(json.dumps(done, ensure_ascii=False), encoding="utf-8")
            print(f"  {job}: 完了 → {done[job]}")
        return 0
    finally:
        LOCK.unlink(missing_ok=True)


async def main():
    print("■ 1回目（2.txt でわざと失敗）")
    c1 = await batch(fail_on="2.txt")
    print(f"  終了コード {c1}")
    print("■ 二重起動の防止を確かめる")
    LOCK.write_text("999999")
    c_dup = await batch()
    LOCK.unlink()
    print(f"  終了コード {c_dup}")
    print("■ 2回目（続きから）")
    c2 = await batch()
    print(f"  終了コード {c2} / 最終の進捗: {json.loads(STATE.read_text(encoding='utf-8'))}")


asyncio.run(main())
