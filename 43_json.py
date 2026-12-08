# -*- coding: utf-8 -*-
"""4-4 結果を機械で受け取る：決めた型（JSON Schema）で返させて、後工程に渡す。

  output_format={"type": "json_schema", "schema": ...} を渡すと、
  ResultMessage.structured_output に、型どおりのデータが入る。
  文章から正規表現で抜き出す方式と違い、書き方の揺れで壊れない。
確かめ方: structured_output が型の検査を通るか、合計が正しいか、止められた操作（permission_denials）は何か。
"""
import asyncio
import json

from claude_agent_sdk import ResultMessage, query

from common import options, workdir

W = workdir("43_json")
(W / "orders.txt").write_text(
    "注文A: ノート 3冊 1冊300円\n注文B: ペン 10本 1本120円\n注文C: ファイル 5冊 1冊450円\n", encoding="utf-8")

SCHEMA = {
    "type": "object",
    "properties": {
        "items": {"type": "array", "items": {
            "type": "object",
            "properties": {"name": {"type": "string"}, "qty": {"type": "integer"}, "amount": {"type": "integer"}},
            "required": ["name", "qty", "amount"]}},
        "total": {"type": "integer"},
    },
    "required": ["items", "total"],
}


def valid(d):
    """外部ライブラリを使わない最小の型検査（後工程に渡す前の関所）。"""
    return (isinstance(d, dict) and isinstance(d.get("total"), int) and isinstance(d.get("items"), list)
            and all(isinstance(i, dict) and {"name", "qty", "amount"} <= set(i) for i in d["items"]))


async def main():
    o = options(W, tools=["Read"], allowed_tools=["Read"], max_turns=5,
                output_format={"type": "json_schema", "schema": SCHEMA})
    res = None
    async for m in query(prompt="orders.txt の注文ごとに金額（数量×単価）を計算し、合計も出してください。", options=o):
        if isinstance(m, ResultMessage):
            res = m
    d = res.structured_output
    print("■ 4-4 構造化出力")
    print("  structured_output:", json.dumps(d, ensure_ascii=False)[:200])
    print("  型の検査:", valid(d), "／ 合計が正しい(900+1200+2250=4350):", isinstance(d, dict) and d.get("total") == 4350)
    print("  止められた操作:", res.permission_denials, "／ 費用の推定", res.total_cost_usd)


asyncio.run(main())
