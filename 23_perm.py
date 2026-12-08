# -*- coding: utf-8 -*-
"""2-4 権限モードの設計：どこまで自動で許すか。

同じ依頼（2つのファイルに書き込む）を、3つの設定で比べる。
  A. default     … 書き込みは許可されていない。人が見ていない自動実行では、確認できずに止まる
  B. acceptEdits … ファイルの編集は自動で許す
  C. can_use_tool … 自分のコードで1件ずつ判定する（.md だけ許し、ほかは理由をつけて断る）
確かめ方: 実際にファイルができたかどうか。
"""
import asyncio

from claude_agent_sdk import (ClaudeSDKClient, PermissionResultAllow,
                              PermissionResultDeny, ResultMessage)

from common import options, run, workdir

PROMPT = "memo.md と memo.txt の2つのファイルを作り、どちらにも hello と1行だけ書いてください。"


def made(w):
    return {n: (w / n).exists() for n in ("memo.md", "memo.txt")}


async def main():
    print("■ A. default（書き込みを許していない）")
    wa = workdir("23_perm_A")
    await run(PROMPT, options(wa, allowed_tools=["Read"], permission_mode="default", max_turns=6))
    print("  できたファイル:", made(wa))

    print("■ B. acceptEdits（編集を自動で許す）")
    wb = workdir("23_perm_B")
    await run(PROMPT, options(wb, allowed_tools=["Read", "Write"], permission_mode="acceptEdits", max_turns=6))
    print("  できたファイル:", made(wb))

    print("■ C. can_use_tool（自分のコードで判定：.md だけ許す）")
    wc = workdir("23_perm_C")
    log = []

    async def judge(tool, data, ctx):
        path = str(data.get("file_path", ""))
        if tool == "Write" and path.endswith(".md"):
            log.append(("許可", tool, path.split("\\")[-1].split("/")[-1]))
            return PermissionResultAllow()
        log.append(("拒否", tool, path.split("\\")[-1].split("/")[-1]))
        return PermissionResultDeny(message="この環境では .md 以外のファイルは作れません")

    # can_use_tool は、1件ずつ問い合わせが来る「会話を続ける形」（ClaudeSDKClient）で使う
    opts = options(wc, allowed_tools=["Read"], permission_mode="default", max_turns=6, can_use_tool=judge)
    async with ClaudeSDKClient(options=opts) as client:
        await client.query(PROMPT)
        async for m in client.receive_response():
            if isinstance(m, ResultMessage):
                print(f"  結果: {(m.result or '').strip()[:120]}")
                print(f"  費用の推定 {m.total_cost_usd} USD")
    print("  判定の記録:", log)
    print("  できたファイル:", made(wc))


asyncio.run(main())
