# -*- coding: utf-8 -*-
"""2-2 最初のエージェント：組み込みツールで1つの仕事を最後まで終わらせる。

仕事: 売上の CSV を読んで、商品ごとの合計を report.md に表で書く。
確かめること: エージェントが道具（Read・Write）を使って最後までやり切ったか、
              そして「終わった」を人の目ではなく、成果物の中身で判定する。
"""
import asyncio
import csv
from collections import defaultdict

from common import options, run, workdir

W = workdir("21_first")
(W / "sales.csv").write_text(
    "日付,商品,数量,単価\n"
    "2026-09-01,ノート,3,300\n2026-09-01,ペン,10,120\n"
    "2026-09-02,ノート,2,300\n2026-09-02,ファイル,5,450\n"
    "2026-09-03,ペン,4,120\n", encoding="utf-8")

# 正解は、エージェントに頼らず自分で計算しておく
expect = defaultdict(int)
with open(W / "sales.csv", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        expect[r["商品"]] += int(r["数量"]) * int(r["単価"])

PROMPT = ("sales.csv を読んで、商品ごとの売上合計（数量×単価の合計）を計算し、"
          "report.md に「商品」「売上合計」の2列の表で書いてください。")

opts = options(W, allowed_tools=["Read", "Write", "Glob"], permission_mode="acceptEdits", max_turns=10)

print("■ 2-2 最初のエージェント")
out = asyncio.run(run(PROMPT, opts))

# 終わったかどうかは、成果物の中身で判定する
rep = W / "report.md"
ok = rep.exists() and all(f"{v:,}" in rep.read_text(encoding="utf-8")
                          or str(v) in rep.read_text(encoding="utf-8") for v in expect.values())
print(f"  正解: {dict(expect)}")
print(f"  report.md: {'あり' if rep.exists() else '無し'} / 中身の合計が正解と一致: {ok}")
