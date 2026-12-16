# 派生プロジェクト展開候補台帳

platform-harnessのリリース済み正典を展開する候補を、ローカルディレクトリではなくGitHub remote単位で管理する。候補登録は自動展開を意味しない。実展開はユーザーが1件を指定したときだけ、対象リポジトリの独立Issue・steering・feature branch・PRとして開始する。

- **台帳確認日**: 2026-07-15
- **確認時のplatform-harness release**: `v1.2.0`
- **展開手順**: `docs/procedures/derived-project-rollout.md`

## 管理規則

### 一意性

- 一意キーは`OWNER/REPOSITORY`形式のGitHub remoteとする。
- 同じremoteを指す通常checkout、worktree、clean clone、運用コピーは別候補として登録しない。
- ローカルパスは一時的な参考情報であり、同期先の識別子に使わない。
- 実展開時にはGitHub上のdefault branch、archive / template状態、最新commitを再確認する。

### Harness generation

| 値 | 意味 |
|---|---|
| `current-neutral` | `AGENTS.md`、中立`docs/procedures/`、複数ハーネスアダプタを持つ現行世代 |
| `legacy-platform-claude` | platform-harness由来だが、正典を`CLAUDE.md`へ内包する旧Claude専用世代 |
| `legacy-sdd` | platform-harness以前の共通SDD原則・steeringを持つ旧世代 |
| `distribution-asset` | 派生製品ではなく、ハーネス配布・実験を目的とする資産 |

### Strategy

| 値 | 意味 |
|---|---|
| `direct-sync` | 現行中立構成があり、release差分だけを同期できる |
| `migrate-then-sync` | 旧構成から中立コアとアダプタへ移行してからrelease差分を同期する |
| `decision-required` | 継続利用・統合・archive等の人による判断が先に必要 |
| `excluded` | 重複コピー、配布資産等で通常の派生プロジェクト展開対象にしない |

### State

```text
candidate
  ├─ user selects → approved → planned → in-progress → verified → synced
  ├─ unsafe / ongoing work → on-hold
  ├─ ownership unclear → decision-required
  └─ duplicate / superseded / distribution only → excluded

any state
  └─ frozen / superseded (human ruling recorded) → excluded
```

- 候補登録だけで展開を開始しない。`candidate`から`approved`へ進めるのは、ユーザーが対象remoteを明示した場合だけとする。
- `synced`は将来releaseへの追随完了を意味しない。`Last source`と最新releaseを比較し、次回の対象指定を待つ。
- `Local caution`は確認日時点の参考情報であり、展開可否は毎回のpreflightで再判定する。
- `on-hold`は阻害要因をG0で裁定・解消し、再preflightの証拠を記録した場合だけ`candidate`または`approved`へ戻す。`decision-required`は人の裁定を記録して`candidate`または`excluded`へ遷移する。
- 凍結・置き換えで同期をやめる場合は、どの状態からでも人の裁定を`Decision / next action`に記録して`excluded`へ遷移してよい。`Strategy`も`excluded`、`Priority`は`-`にし、`Last source`は同期をやめた時点の記録として残す。
- `Last source`は未展開を`none`、履歴を確定できない場合を`unknown (investigate)`、展開済みを`vX.Y.Z / <7〜40桁のcommit SHA>`で表す。

## 展開候補

| Remote | Repository URL | Lineage evidence | Harness generation | Strategy | Priority | State | Last source | Last inspected | Local caution | Decision / next action |
|---|---|---|---|---|---|---|---|---|---|---|
| `kanan4gh/project-uroboros-neo` | https://github.com/kanan4gh/project-uroboros-neo | READMEにplatform-harness template由来を明記。`AGENTS.md`と3ハーネス資産あり | `current-neutral` | `excluded` | - | `excluded` | `v1.7.0 / 5b858dc` | 2026-12-13 | 凍結のため同期しない。v1.7.0 時点の差分の記述は、この行の変更前の版(git 履歴)にある | 2026-12-13 に研究の記録として凍結(v1.7.0 のまま同期しない。最後の同期は neo PR #48)。役割は platform-harness の WP・リリースと task3b での検証に移った。開いていた Issue 12件は棚卸しして閉じ、残りは platform-harness の #90〜#93 へ移した。リポジトリは archive した(2026-12-13) |
| `kanan4gh/outfit-studio` | https://github.com/kanan4gh/outfit-studio | PR #26で`AGENTS.md`とClaude Code / Codex / Kiroの3ハーネス構成へ移行済み | `current-neutral` | `direct-sync` | P0 | `synced` | `v1.4.0 / 2bd61f1` | 2026-07-24 | 通常checkoutの未追跡hooks・coverage・Playwright等は残存。次回もclean clone / worktreeを使用。steering_lintに outfit固有差分(LEGACY grandfather・PLACEHOLDER拡張)あり、direct-sync時は温存する | outfit-studio PR #34 で`v1.4.0`をdirect-sync(候補2〜6相当、固有差分温存)。PR #22は不要としてcloseし、PR #26で同期完了。次回はユーザー指定時に新しいplatform-harness releaseとの差分をdirect-sync |
| `kanan4gh/dev-tasks2-py` | https://github.com/kanan4gh/dev-tasks2-py | PR #27で`AGENTS.md`とClaude Code / Codex / Kiroの3ハーネス構成へ移行済み | `current-neutral` | `direct-sync` | P1 | `synced` | `v1.7.0 / 5b858dc` | 2026-08-29 | steering_lintに派生固有差分(移行前18ステアリングのLEGACY grandfatherと契約テスト)あり、direct-sync時は温存する。台帳検査6件は正典側資産のため未取り込み。`.gitignore`は適応度計測のため`.steering/*`を無視しない。`pyproject.toml`は`[tool.ruff.lint] select`を明示(ruff既定のバージョン変動対策)。`.devcontainer/`はプロダクト固有(AWS CLI手動導入 + Obsidianマウント) | dev-tasks2-py PR #31 で`v1.7.0`をdirect-sync(Replace 6 / Merge 1 / Add 2 / Exclude 1、G2競合なし)。`scripts/steering_lint.py`は3-wayマージで解決し、`diff(v1.6.1, 同期前)`と`diff(v1.7.0, 同期後)`がともに53行で一致することを確認。G3は不要(direct-syncでアダプタ構成・権限・フックの変更なし)。次回はユーザー指定時に新しいplatform-harness releaseとの差分をdirect-sync |
| `kanan4gh/agentcore-work-neo` | https://github.com/kanan4gh/agentcore-work-neo | READMEにplatform-harness template由来を明記。`AGENTS.md`と3ハーネス資産あり | `current-neutral` | `direct-sync` | P1 | `on-hold` | `v1.6.1 / 6b13140` | 2026-08-29 | 学習型プロジェクト(書籍の写経)。派生固有拡張として**学習パス**を実装済み(`scripts/steering_lint.py`に`LEARNING_PATTERN`・`has_learning_declaration()`・新規検査C6、`AGENTS.md`・`docs/procedures/`4件・`.claude/`2件)。正典へ未環流のため、direct-sync時は温存する。確認時点でfeature branchに滞在し写経途中の未追跡ファイルあり、ステアリング1件が`paused` | 進行中の学習作業があるため`on-hold`(Issue #59で登録)。展開はG0で章の区切りを待つか裁定し、clean clone / worktreeを用意する。台帳の project-uroboros-neo 行に記した凍結に伴い、同リポジトリでの検討は終了した。学習パスを正典へ返すか別系統の正典とするかは、石原さんの判断を待つ |
| `kanan4gh/task3b` | https://github.com/kanan4gh/task3b | 配布テンプレート v1.9.0(18bb9e4)から作成。`.platform-harness-source.json` あり | `current-neutral` | `direct-sync` | P1 | `synced` | `v1.13.0 / 98cae36` | 2026-12-17 | 学習・棚卸し用の個人タスク管理アプリ。`pyproject.toml`(依存・build-system)・`uv.lock`が記録済みの差分。ルートの `.gitignore`(`/data/`)はプロジェクトゾーンとして保持(記録の行は v1.13.0 の移行で消した)。タグ v0.1.0 は v1.9.0 のままの対照として保持する(R4 の対照) | task3b PR #9（マージ f4dcddc）で v1.13.0 へ移行(手で同期、R-M2)。Git の除外設定の分離への移行を行った。軽量パスの廃止への移行は不要。G2 なし、G3 不要。任意ワークフローは無効のまま。R4 の「処理」側。次回はユーザー指定時に direct-sync |
| `kanan4gh/agentcore-work` | https://github.com/kanan4gh/agentcore-work | `CLAUDE.md`にplatform-harness SOURCE、READMEにharnessed by platform-harness | `legacy-platform-claude` | `migrate-then-sync` | P1 | `on-hold` | `none` | 2026-07-15 | 執筆中のtracked / untracked変更あり | 執筆作業が安全な区切りに達した後に移行 |
| `kanan4gh/dev-tasks2` | https://github.com/kanan4gh/dev-tasks2 | 旧SDD原則とsteeringを持つTypeScript版 | `legacy-sdd` | `migrate-then-sync` | P2 | `decision-required` | `none` | 2026-07-15 | 同一remoteのローカルコピーが複数ある | 継続利用するremote / checkoutを決めてから移行 |
| `kanan4gh/project-ouroboros` | https://github.com/kanan4gh/project-ouroboros | 旧platform-harness SOURCEを持つ実験プロジェクト | `legacy-platform-claude` | `excluded` | - | `excluded` | `none` | 2026-12-13 | localはfeature branch上(2026-07-15 時点。2026-12-13 は確かめていない) | `project-uroboros-neo`で置き換え済みと裁定(2026-12-13。その neo も同日に凍結)。同期しない。2026-12-13 に確かめたのは GitHub の metadata だけ(archive されていない、最終 push は 2026-07-07 で前回の確認日 2026-07-15 より前)で、中身とローカルの checkout は確かめていない。archive は別に決める |
| `kanan4gh/platform-harness-engineering` | https://github.com/kanan4gh/platform-harness-engineering | platform-harness派生のハーネス開発作業場とREADMEに明記 | `legacy-platform-claude` | `decision-required` | - | `decision-required` | `none` | 2026-07-15 | local mainにtasklist変更あり | 現行platform-harnessへ統合済みならarchiveを別Issueで判断 |
| `kanan4gh/platform-harness-for-codex` | https://github.com/kanan4gh/platform-harness-for-codex | ハーネス配布・実験用remote | `distribution-asset` | `excluded` | - | `excluded` | `none` | 2026-07-15 | 派生製品として数えない | 配布資産として別管理 |
| `kanan4gh/platform-harness-for-kiro` | https://github.com/kanan4gh/platform-harness-for-kiro | Kiroユーザー向けtemplate remote | `distribution-asset` | `excluded` | - | `excluded` | `none` | 2026-07-15 | 派生製品として数えない | 配布資産として別管理 |

## 重複ローカルコピーの除外

| Local path | 対応remote | 扱い |
|---|---|---|
| `/Users/akiraishihara/aiwork/operated/outfit-studio` | `kanan4gh/outfit-studio` | 運用コピー。候補を増やさず、preflight・編集・同期対象から除外 |
| `/Users/akiraishihara/aiwork/Claude-code-book/dev-tasks2` | `kanan4gh/dev-tasks2` | 同一remoteの別コピー。実展開時に正とするcheckoutを人が選ぶ |
| `/Users/akiraishihara/aiwork/temp/dev-tasks2` | `kanan4gh/dev-tasks2` | 一時コピー。同期先として数えない |

## オンデマンド運用

1. ユーザーがこの台帳からremoteを1件指定する。
2. 実行エージェントは候補行を出発点にするが、GitHub metadataとローカル状態を再取得する。
3. 対象リポジトリに独立Issue・steering・feature branchを作成し、同期元release / commitを固定する。
4. `docs/procedures/derived-project-rollout.md`に従って、差分同期または移行後同期を行う。
5. PRマージ後、`State`、`Last source`、`Last inspected`、`Decision / next action`を更新する。

候補登録、platform-harness release作成、他候補の同期完了をトリガーにした自動展開は行わない。複数remoteへの一括Issue・一括branch・一括PRも作らない。
