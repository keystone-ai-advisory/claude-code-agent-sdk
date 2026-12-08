# -*- coding: utf-8 -*-
"""3-5 外部の道具をつなぐ：既存の MCP サーバーを「使う側」だけ。

公開されているファイルシステム用の MCP サーバーを、このサンプルの作業フォルダだけに絞ってつなぐ。
組み込みの道具は渡さない（tools=[]）ので、エージェントは MCP の道具しか使えない。
確かめ方: 使った道具の名前が mcp__fs__ で始まるか、ファイルの中身を正しく答えたか。
サーバーの作り方は別講座（ステートレスMCP実践）で扱う。
"""
import asyncio
import sys

from common import options, run, workdir

W = workdir("34_mcp")
(W / "note.txt").write_text("合言葉は「あおぞら」です。", encoding="utf-8")

# 【実測】Windows では npx を直接起動できず、サーバーが上がらなかった。cmd /c 経由で起動する
IS_WIN = sys.platform == "win32"
cmd = ("cmd", ["/c", "npx", "-y", "@modelcontextprotocol/server-filesystem", str(W)]) if IS_WIN else       ("npx", ["-y", "@modelcontextprotocol/server-filesystem", str(W)])
SERVERS = {"fs": {"type": "stdio", "command": cmd[0], "args": cmd[1]}}
errs = []

# 【実測】strict_mcp_config を付けないと、ログイン中の claude.ai のコネクタ（Gmail・Drive 等）まで
#        エージェントに見えていた。渡したサーバーだけを使わせる
o = options(W, mcp_servers=SERVERS, strict_mcp_config=True, tools=[],
            # 読み取り系だけを許す。書き込み系（write_file・edit_file など）はサーバーにあっても許さない
            allowed_tools=["mcp__fs__read_text_file", "mcp__fs__read_file", "mcp__fs__list_directory",
                           "mcp__fs__search_files", "mcp__fs__list_allowed_directories", "mcp__fs__get_file_info"],
            max_turns=6, stderr=lambda line: errs.append(line))
print("■ 3-5 MCP を使う側")
r = asyncio.run(run("note.txt に書かれている合言葉を答えてください。", o))
print("  MCP の道具だけを使った:", bool(r["tools"]) and all(t.startswith("mcp__fs__") for t in r["tools"]))
print("  合言葉を正しく答えた:", "あおぞら" in (r["result"] or ""))
if errs:
    print("  起動時のエラー出力（先頭）:", [e[:100] for e in errs[:3]])
