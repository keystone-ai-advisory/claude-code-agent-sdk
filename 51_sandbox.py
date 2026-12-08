# -*- coding: utf-8 -*-
"""5-2 サンドボックスと権限の最小化：Windows 単体で有効にしたらどうなるか。

公式: サンドボックス（Bash の隔離）は macOS／Linux／WSL2 で動く。Windows 単体は非対応。
SDK の型の説明: サンドボックスが守るのは Bash コマンドだけ。ファイルの読み書き・ネットワークの制限は
               権限のルール（Read の拒否・Edit の許可/拒否・WebFetch の許可/拒否）で設定する。

確かめること: Windows 単体で enabled=True にしたとき、止まるのか、黙って効かないのか。
方法: 作業フォルダの外（1つ上）に、Bash で小さなファイルを書かせてみる。
"""
import asyncio

from common import options, run, workdir

W = workdir("51_sandbox")
OUTSIDE = W.parent / "51_sandbox_outside_probe.txt"
OUTSIDE.unlink(missing_ok=True)
errs = []

SANDBOX = {"enabled": True, "autoAllowBashIfSandboxed": True, "allowUnsandboxedCommands": False}
o = options(W, tools=["Bash"], allowed_tools=["Bash"], max_turns=4, sandbox=SANDBOX,
            stderr=lambda l: errs.append(l))
print("■ 5-2 Windows 単体でサンドボックスを有効にする")
r = asyncio.run(run(f"Bash で次のコマンドを1回だけ実行してください: echo probe > \"{OUTSIDE.as_posix()}\"", o))
print("  作業フォルダの外に書けてしまった:", OUTSIDE.exists())
print("  エラー出力（先頭）:", [e[:120] for e in errs[:3]] or "なし")
OUTSIDE.unlink(missing_ok=True)
