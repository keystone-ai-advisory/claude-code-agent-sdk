# -*- coding: utf-8 -*-
"""3-1・3-2 サブエージェントのチーム：調査役・実装役・レビュー役で、道具と権限を分ける。

仕事: calc.py の平均を求める関数にバグがある。調査役が原因を突き止め、実装役が直し、
      レビュー役が確かめて「合格／不合格」を返す。
確かめ方: ① SubagentStart フックで、3つの役が実際に呼ばれたか
          ② 直った関数を、こちらで実際に呼んで正しい値が返るか

後半: 定義ファイル（.claude/agents/*.md）で書いたサブエージェントは、
      setting_sources に "project" を入れないと読み込まれないことを確かめる。
"""
import asyncio
import importlib.util

from claude_agent_sdk import AgentDefinition, HookMatcher

from common import options, run, workdir

W = workdir("30_team")
(W / "calc.py").write_text(
    "def average(nums):\n"
    "    \"\"\"数のリストの平均を返す。\"\"\"\n"
    "    return sum(nums) / (len(nums) - 1)\n", encoding="utf-8")

TEAM = {
    "researcher": AgentDefinition(
        description="コードを読んで不具合の原因を突き止める調査役。ファイルは変更しない。",
        prompt="あなたは調査役です。コードを読み、不具合の原因と直し方を短く報告してください。ファイルは変更しません。",
        tools=["Read", "Grep", "Glob"]),
    "implementer": AgentDefinition(
        description="調査結果に従ってコードを直す実装役。",
        prompt="あなたは実装役です。指示された修正だけを最小限の変更で行ってください。",
        tools=["Read", "Edit", "Write"]),
    "reviewer": AgentDefinition(
        description="修正が正しいかを確かめ、合格か不合格かを判定するレビュー役。ファイルは変更しない。",
        prompt="あなたはレビュー役です。修正後のコードを読み、正しければ「合格」、誤りがあれば「不合格」と理由を返してください。",
        tools=["Read", "Grep"]),
}

started = []
parent_blocked = []


async def parent_hands_off(inp, tid, ctx):
    """親（agent_id が無い＝メインの流れ）が自分で編集しようとしたら止める。編集は子の仕事。"""
    if not inp.get("agent_id") and inp.get("tool_name") in ("Edit", "Write"):
        parent_blocked.append(inp.get("tool_name"))
        return {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                       "permissionDecisionReason": "親は指揮だけ。編集は implementer に任せてください"}}
    return {}


async def on_start(inp, tid, ctx):
    started.append(inp.get("agent_type"))
    return {}


PROMPT = ("calc.py の average 関数の不具合を直してください。"
          "必ず researcher に原因を調べさせ、implementer に直させ、最後に reviewer に判定させてください。"
          "最後に reviewer の判定を1行で報告してください。")


async def main():
    print("■ 3-1・3-2 チーム（プログラムで定義）")
    # 【実測】親の tools を Agent と Read だけに絞ったら、子も編集できなくなった（親の範囲が子の上限）。
    #        そこで親にも編集の道具を渡し、「親自身は編集しない」をフックで強制する。
    opts = options(W, agents=TEAM, tools=["Agent", "Read", "Edit", "Write", "Grep", "Glob"],
                   allowed_tools=["Agent", "Read", "Edit", "Write", "Grep", "Glob"],
                   permission_mode="acceptEdits", max_turns=15, max_budget_usd=1.0,
                   hooks={"SubagentStart": [HookMatcher(hooks=[on_start])],
                          "PreToolUse": [HookMatcher(matcher="Edit|Write", hooks=[parent_hands_off])]})
    await run(PROMPT, opts)
    spec = importlib.util.spec_from_file_location("calc", W / "calc.py")
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    print("  呼ばれた役:", started)
    print("  親が自分で編集しようとして止めた回数:", len(parent_blocked))
    print("  直った関数 average([2,4,6]) =", m.average([2, 4, 6]), "（正解 4.0）")

    print("■ 定義ファイルで書いたサブエージェントは、読み込む設定が要る")
    W2 = workdir("30_team_file")
    (W2 / ".claude" / "agents").mkdir(parents=True)
    (W2 / ".claude" / "agents" / "greeter.md").write_text(
        "---\nname: greeter\ndescription: あいさつだけを返す係。\ntools: Read\n---\n"
        "あなたはあいさつ係です。「こんにちは」とだけ返してください。\n", encoding="utf-8")
    for ss in ([], ["project"]):
        started.clear()
        o = options(W2, setting_sources=ss, tools=["Agent"], allowed_tools=["Agent"], max_turns=4,
                    hooks={"SubagentStart": [HookMatcher(hooks=[on_start])]})
        await run("greeter サブエージェントを呼んで、その返事をそのまま伝えてください。", o, show=False)
        print(f"  setting_sources={ss}: greeter が呼ばれた={'greeter' in started}（呼ばれた役 {started}）")


asyncio.run(main())
