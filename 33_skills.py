# -*- coding: utf-8 -*-
"""3-4 Skills と Plugins で「チームの型」を配る。

  前半: プロジェクトの .claude/skills/<名前>/SKILL.md に「レポートの型」を書いておき、
        エージェントがその型に従って書くかを確かめる（setting_sources に "project" が要る）
  後半: 同じ型をプラグインに束ね、plugins=[{"type": "local", "path": ...}] で読み込ませる
確かめ方: Skill の道具が使われたか、成果物が型どおりか（決めた2つの見出しがあるか）。
"""
import asyncio

from common import options, run, workdir

SKILL = ("---\nname: sales-report\n"
         "description: 売上のCSVからレポートを書くときに使う。社内の決まった書式で書く。\n---\n"
         "# 売上レポートの書式\n\n"
         "レポートは必ず次の2つの見出しだけで書くこと。\n\n"
         "## 合計\n全商品の売上合計を1行で書く。\n\n"
         "## 最も売れた商品\n商品名と売上を1行で書く。\n")
CSV = "商品,売上\nノート,1500\nペン,1680\nファイル,2250\n"
PROMPT = "sales.csv から売上レポートを report.md に書いてください。"


def check(w):
    p = w / "report.md"
    if not p.exists():
        return "report.md なし"
    t = p.read_text(encoding="utf-8")
    return f"見出し『合計』={'## 合計' in t} / 『最も売れた商品』={'## 最も売れた商品' in t} / 5,430={('5430' in t) or ('5,430' in t)}"


async def main():
    print("■ 前半：プロジェクトの Skill")
    w = workdir("33_skills")
    (w / ".claude" / "skills" / "sales-report").mkdir(parents=True)
    (w / ".claude" / "skills" / "sales-report" / "SKILL.md").write_text(SKILL, encoding="utf-8")
    (w / "sales.csv").write_text(CSV, encoding="utf-8")
    o = options(w, setting_sources=["project"], skills="all",
                allowed_tools=["Skill", "Read", "Write"], permission_mode="acceptEdits", max_turns=8)
    r = await run(PROMPT, o)
    print("  Skill を使った:", "Skill" in r["tools"], "／", check(w))

    print("■ 後半：プラグインに束ねて配る")
    w2 = workdir("33_plugin")
    plug = w2 / "_plugins" / "team-kit"
    (plug / ".claude-plugin").mkdir(parents=True)
    (plug / ".claude-plugin" / "plugin.json").write_text(
        '{"name": "team-kit", "version": "0.1.0", "description": "社内のレポート書式をまとめたプラグイン"}', encoding="utf-8")
    (plug / "skills" / "sales-report").mkdir(parents=True)
    (plug / "skills" / "sales-report" / "SKILL.md").write_text(SKILL, encoding="utf-8")
    (w2 / "sales.csv").write_text(CSV, encoding="utf-8")
    o2 = options(w2, plugins=[{"type": "local", "path": str(plug)}], skills="all",
                 allowed_tools=["Skill", "Read", "Write"], permission_mode="acceptEdits", max_turns=8)
    r2 = await run(PROMPT, o2)
    print("  Skill を使った:", "Skill" in r2["tools"], "／", check(w2))


asyncio.run(main())
