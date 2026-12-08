# Claude Code × Agent SDK 実装講座 サンプルコード

Udemy の講座「Claude Code×Agent SDK 実装講座」で使うサンプルコード一式です。
章ごとに1本ずつ、そのまま動かせる形にしてあります。ファイル名の先頭の番号が、講座の章と回に対応しています。

## 動かす前に

- Python 3.10 以上（収録では 3.13.7）
- Claude Code（収録では 2.1.251）。先にインストールして、ログインを済ませておきます
- Claude Agent SDK（収録では 0.2.157）

```
pip install -r requirements.txt
python 00_smoke.py
```

`00_smoke.py` で「結果: 動作確認OK」と出れば準備は完了です。

## 費用と安全のための決まり（common.py）

すべてのサンプルは `common.py` の設定を通して動きます。

- **個人の設定を読み込まない**（`setting_sources=[]`）。読み込むと、振る舞いも費用も人によって変わります
- **1回あたりの費用に上限を付ける**（`max_budget_usd=0.50`）
- **作業はサンプルごとの専用フォルダ（work/）の中だけ**。実行のたびに作り直します

モデルは `common.py` の `MODEL` の1か所で変えられます（既定は sonnet）。

## 入っているもの

| ファイル | 章 | 内容 |
|---|---|---|
| 00_smoke.py | 準備 | 最小の動作確認 |
| 01_settings_compare.py | 1章 | 設定の読み込みで、振る舞いと費用がどう変わるか |
| 21_first.py | 2-2 | 最初のエージェント：組み込みツールで1つの仕事を最後まで |
| 22_session.py | 2-3 | セッションの継続と分岐 |
| 23_perm.py | 2-4 | 権限モードの設計：どこまで自動で許すか |
| 24_hooks.py | 2-5 | フックで振る舞いを差し込む：止める・記録する・知らせる |
| 24b_hooks_strict.py | 2-5 補足 | Windows では「Bash を止めるフック」だけでは足りない |
| 30_team.py | 3-1・3-2 | サブエージェントのチーム：調査役・実装役・レビュー役 |
| 32_orchestrate.py | 3-3 | SDK から指揮する：並べて配る・結果をつなぐ・失敗分だけやり直す |
| 33_skills.py | 3-4 | Skills と Plugins で「チームの型」を配る |
| 34_mcp.py | 3-5 | 既存の MCP サーバーを「使う側」としてつなぐ |
| 35_project_leak.py | 1-2・5-5 補足 | setting_sources ごとに、何がどれだけ読み込まれるか |
| 35b_sdk_strict.py | 5-1 補足 | MCP を渡したものだけにすると文脈が減るか |
| 40_headless.py | 4-1 | claude -p と出力形式の使い分け |
| 40b_headless_context.py | 4-1 補足 | claude -p の文脈に何が乗っているかを切り分ける |
| github_workflows/ | 4-2 | GitHub Actions の設定例（@claude で呼ぶ形・毎晩動かす形） |
| 42_batch.py | 4-3 | 夜間バッチ：失敗したら止まる・途中から再開・二重に走らせない |
| 43_json.py | 4-4 | 決めた型（JSON Schema）で結果を返させて、後工程に渡す |
| 50_cost.py | 5-1 | コストを測って上限を作る |
| 51_sandbox.py | 5-2 | サンドボックスと権限の最小化 |
| 52_injection.py | 5-3 | プロンプトインジェクションへの備え |
| 53_eval.py | 5-4 | 固定の課題と自動の合否判定で、変更のたびに測る |
| 53b_eval_debug.py | 5-4 補足 | 落ちた課題で、実際に何と答えたかを見る |
| 54_monitor.py | 5-5 | 監視とログ：何を残し、何を合図に止めるか |
| 55_versions.py | 5-6 | 版の変化に追いつく：壊れる前に気づく |
| 60_capstone.py | 6-1 | 総仕上げ：調査→実装→レビューのチームを毎晩の形で1本通す |

GitHub Actions の設定例を使うときは、`github_workflows/` の中身を自分のリポジトリの `.github/workflows/` に置き、
リポジトリの Secrets に `CLAUDE_CODE_OAUTH_TOKEN` を登録します（`claude setup-token` で発行できます）。

## 注意

- 動かすと Claude の利用料がかかります。費用の上限は `common.py` で決めています
- SDK と Claude Code は版の動きが速いサンプルです。動かないときは、まず `55_versions.py` で版を確かめてください
- 収録時点（2026年9月）の版で動作を確かめています
