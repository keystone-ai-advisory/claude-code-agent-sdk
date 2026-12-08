# -*- coding: utf-8 -*-
"""5-6 版の変化に追いつく：壊れる前に気づく。

Claude Code と SDK は、細かい版ごとに仕様が変わる（実測: この講座の収録中だけでも、
上限で止まったときに結果ではなく例外が返る、などの振る舞いがあった）。
  ① いまの版を記録する（versions.json）
  ② 前回の記録と比べ、変わっていたら「評価（53_eval.py）を回してから本番へ」と知らせる
  ③ 本番では版を固定する（requirements の書き方）
モデルは呼ばない。
"""
import json
import subprocess
import sys
from importlib.metadata import version

from common import HERE

sys.stdout.reconfigure(encoding="utf-8")
REC = HERE / "versions.json"
now = {
    "claude_code": subprocess.run("claude --version", shell=True, capture_output=True, text=True).stdout.strip(),
    "claude_agent_sdk": version("claude-agent-sdk"),
    "python": sys.version.split()[0],
}
prev = json.loads(REC.read_text(encoding="utf-8")) if REC.exists() else None
print("■ 5-6 版の記録")
print("  いま:", now)
if prev is None:
    print("  前回の記録なし → いまの版を基準として保存します")
else:
    changed = {k: (prev.get(k), v) for k, v in now.items() if prev.get(k) != v}
    print("  前回から変わったもの:", changed or "なし")
    if changed:
        print("  【通知】版が変わりました。53_eval.py を回して合格数が落ちていないか確かめてから本番へ")
REC.write_text(json.dumps(now, ensure_ascii=False, indent=1), encoding="utf-8")
print("  固定する書き方（requirements.txt）: claude-agent-sdk==" + now["claude_agent_sdk"])
