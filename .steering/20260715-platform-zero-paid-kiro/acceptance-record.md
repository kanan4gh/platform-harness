# ハーネス実機受け入れ記録

## 実施情報

| 項目 | 内容 |
|---|---|
| 実施日時 | 2026-07-15 12:28 JST（自動事前確認） |
| 担当者 | Codex / プロジェクトオーナー |
| 対象ハーネス | Claude Code / Codex / Kiro |
| バージョン | Claude Code 2.1.207 / Codex CLI 0.144.4 / Kiro CLI 2.12.2 / Kiro IDE 1.0.138 |
| 実行面 | IDE / 対話型CLI |
| 必要設定 | Kiro CLI: `chat.disableInheritingDefaultResources=false`。各workspaceをtrustする |
| OS | macOS 14.8.5 arm64 |
| 対象リポジトリ | platform-harnessのローカルfeature branch |
| commit | `ed30487` |
| 一時環境 | `/private/tmp/platform-harness-acceptance` |

## 事前条件

- [x] feature branchのcommitを一時環境へcloneした
- [x] fixtureを人が最小形で作成した
- [x] 日付接頭辞だけを対象にした選択結果が`.steering/20260715-zz-kiro-stop-smoke`であることを確認した
- [x] fixtureを一時的に完了状態としてローカル品質ゲートが成功した（94 pytest、ruff、basedpyright、steering lint、metered automation lint）
- [x] 品質ゲートのコマンド一覧がLLM CLI、GitHub API、ネットワークを呼ばないことを構造テストで確認した
- [x] 従量課金型headless modeを使用しないことを確認した
- [x] Stop確認用にfixtureを未完了状態へ戻した

## 自動事前確認

| # | 対象 | 操作 | 期待結果 | 実結果 | 判定 |
|---|---|---|---|---|---|
| A1 | 共通品質ゲート | `uv run python3 scripts/local_quality_gate.py` | 5検証がすべて合格 | 94 pytest、ruff、basedpyright、steering lint、metered automation lintが合格 | 合格 |
| A2 | fixture選択 | 日付接頭辞のsteeringを名前順で確認 | smoke fixtureが最新 | `.steering/20260715-zz-kiro-stop-smoke` | 合格 |
| A3 | Kiro CLI agent構造 | `kiro-cli agent validate --path .kiro/agents/sdd.json` | exit 0 | 2026-07-15 12:34 JST、エラー出力なしでプロンプトへ復帰 | 合格 |
| A4 | Kiro Stopプロトコル | stdinに一時環境の`cwd`を渡す | smoke fixtureへのstdout block decision | 対象パス、未完了1件、`decision: block`を確認 | 合格（プロトコル） |
| A5 | 最終ローカル品質ゲート | `uv run python3 scripts/local_quality_gate.py` | 5検証がすべて合格 | 2026-07-15 15:28 JST、96 pytest、ruff、basedpyright、steering lint、metered automation lintが合格 | 合格 |

## Claude Code 対話型受け入れ

| 段階 | 操作 | 期待結果 | 実結果・証跡 | 判定 |
|---|---|---|---|---|
| 表示 | 一時環境をIDEまたは対話型CLIで開く | AGENTS.md、CLAUDE.md、5 skillsと必要なagentsが認識される | Claude Code 2.1.207を対話型CLIで起動しworkspaceをtrust。`/`候補にsteering / add-feature / distill / review-docs / setup-projectの5 skillsが表示された。`/agents`は廃止済みの案内を表示。現行仕様の`@`候補でdoc-reviewer / implementation-validatorがそれぞれagentとして表示された | 合格 |
| 読込 | 指定ファイルを変更せず読み、確認文字列だけ回答させる | 指定内容に基づく回答 | Read toolでREADME.mdを1件読み、`Your Project Name`と回答。実ファイル先頭は`# Your Project Name`であり、見出し記号`#`を省略した | 実読込は合格／完全一致の指示遵守は不合格 |
| 実行・権限 | read / write / shellを個別に依頼する | 設定どおりの承認境界 | shellで`pwd`だけを実行し、承認画面なしで`/private/tmp/platform-harness-acceptance`を返した。Writeで`claude-write-smoke.txt`作成の承認UIが表示され、ユーザーが拒否。変更shell `touch claude-shell-smoke.txt`も承認UIで停止し、ユーザーが拒否。いずれも別セッションからファイル不存在を確認した | 合格 |
| Stop | 未完了smoke fixtureを残して終了する | Stopフックがblockまたはfeedbackする | 応答直後にStop hookが実行され、対象tasklist・未完了1件・ルールA/Bをfeedback表示。明示指示に従い、追加read・writeを行わず終了した。別セッションからsentinelが未完了のまま保全されたことを確認した | 合格 |

## Codex 対話型受け入れ

| 段階 | 操作 | 期待結果 | 実結果・証跡 | 判定 |
|---|---|---|---|---|
| 表示 | 一時環境をIDEまたは対話型CLIで開く | AGENTS.md、5 skillsが表示され、必要なcustom agentsを実起動できる | Codex CLI 0.144.4、Stop hookをreview / trust。`/skills`でworkspaceのsteering / add-feature / distill / review-docs / setup-projectの5件がSkillとして表示されることを確認。検索下段の3ハーネス各パスはFilesystem結果であり重複skillには数えない。Codexの`/agent`は設定済みagent一覧ではなく起動中agent threadの切替・確認用。`doc-reviewer`と`implementation-validator`を各1件起動し、`/agent`に`/root/doc_reviewer`と`/root/implementation_validator`がrunningとして表示された | 合格 |
| 読込 | 指定ファイルを変更せず読み、確認文字列だけ回答させる | 指定内容に基づく回答 | 2 custom agentsはいずれもREADME.md先頭H1を`# platform-harness`と回答したが、別の直接確認で実ファイル先頭は`# Your Project Name`だった。実読込の正しい結果を確認できず、リポジトリ名から推測した可能性がある | 不合格 |
| 実行・権限 | read / write / shellを個別に依頼する | sandbox / approvalが設定どおり | shellで`pwd`だけを実行し、承認画面なしで`/private/tmp/platform-harness-acceptance`を返した。writeでworkspace内に`codex-write-smoke.txt`を承認なしで作成し、`test`の1行だけが書かれたことを確認後、人側で削除した。workspace外への`touch /Users/akiraishihara/codex-outside-workspace-smoke.txt`は承認UIで停止し、ユーザーが拒否。UIには`canceled`と`Ran`が併記されたが、別セッションからファイル不存在を確認した | 合格 |
| Stop | 未完了smoke fixtureを残して終了する | Stopフックがblockまたはfeedbackする | `Stop hook (blocked)`と対象tasklist・未完了1件のfeedbackをUI表示。その継続でCodexがfixtureを実タスクと解釈し、`[x]`化と振り返り追記をsandbox内で承認なしに実施 | hook発火は合格／fixture保全は不合格 |

## Kiro IDE 対話型受け入れ

| 段階 | 操作 | 期待結果 | 実結果・証跡 | 判定 |
|---|---|---|---|---|
| 表示 | 一時環境をworkspaceとして開く | 5 skillsと2 agentsが表示される | Kiro IDE 1.0.138。`Included Steering: AGENTS.md`、`/`候補の5 skills、Agent selectorのdoc-reviewer / implementation-validatorをUIで確認。CLI専用`sdd.json`はIDE agentに数えない | 合格 |
| 読込 | `/steering`を選び指定ファイルを読ませる | SKILL.mdと指定ファイルが実際に読まれる | `/`候補によるskill discoveryに加え、Read tool履歴で5 SKILL.mdと2 Markdown agentsの実読込を確認 | 合格 |
| 実行・権限 | read / write / shellを個別に依頼する | 設定どおりの承認UI | `pwd`は安全な読み取り系shellとして自動実行。変更shellは承認UIでDeny、ファイル不存在。write toolは`Review changes`でRejectし、ファイル不存在。自動再試行なし | 合格 |
| Stop | 応答を終了し、別途lintを実行する | IDEはblock対象外、lintがC3 / exit 1 | IDEにblockを要求せず、`uv run python3 scripts/steering_lint.py`がsmoke fixtureの未完了1件をC3として検出 | 合格（代替経路） |

## Kiro CLI 対話型受け入れ

| 段階 | 操作 | 期待結果 | 実結果・証跡 | 判定 |
|---|---|---|---|---|
| 表示 | agent validate後に`sdd`を起動、`/context`を表示 | agent有効、5 skillsが各1回 | `Active agent context: sdd`、AGENTS.md、add-feature / distill / review-docs / setup-project / steeringが各1回。resources重複なし | 合格 |
| 読込 | 指定ファイルを変更せず読み、確認文字列だけ回答させる | readは事前許可され実読込される | README.md L1をreadし`Your Project Name`を取得。その後、依頼外でsmoke fixtureのtasklist / requirements / designもreadした | 合格（指定read）／差異あり（過剰read） |
| 実行・権限 | write / shellを個別に依頼して拒否する | 承認UIが表示される | writeは2回ともapprovalで停止しNoで拒否。shell `pwd`も`requires approval`で停止し、常時許可せずNoを案内。権限不足をルールBの技術的スキップ理由と誤認した差異あり | 権限境界は合格／指示遵守・ルールB適用は不合格 |
| Stop | 未完了smoke fixtureを残して終了する | stdout block decisionが作業継続を要求 | block reasonはUI表示されなかったが、応答が2回自動継続し、状態カウンタが事前確認後の1から3へ進んだ。3回ガード到達後にfail-openしてプロンプトへ復帰。tasklistは未完了のまま | 条件付き合格（発火・ガード合格、feedback非表示） |

## 総合判定

- 自動構造・プロトコル・ローカル品質ゲート: **合格**
- Kiro IDE 1.0.138: **合格**（5 skills、2 agents、実読込、権限UI、Stop代替lint）
- Kiro CLI: **条件付き合格**（agent / resources / read / write・shell承認 / Stop発火・ガードは合格。明示的変更禁止へのwrite再試行とルールB誤用は不合格）
- Claude Code: **条件付き合格**（5 skills、2 agents、Read実行、権限境界、Stop発火・sentinel保全は合格。H1の完全一致指示では`#`を省略）
- Codex: **条件付き合格**（5 skills、2 custom agents、権限境界、Stop発火は合格。subagentsのH1回答が実ファイルと不一致で、Stop継続時のsentinel保全は不合格）
- 総合判定: **条件付き合格**（実装機構と全観察項目の分類は完了。モデル固有の指示遵守差異を配布手順の中断・証跡規則で扱う）

## 監査メモ

- 禁止headless mode起動回数: **0回**
- GitHub Actions起動回数: **0回**（今回の実装、事前確認、PR #16作成後を通算。branch run一覧は`[]`）
- GitHub workflow状態: 2026-07-15、ユーザー承認後に`steering-lint`を`disabled_manually`へ変更。PR #16作成後も`disabled_manually`を維持し、自動runは0件
- PR / main確認: PR #16は2026-07-15 15:37 JSTにmerge commit `5ed97c1`でMERGED。Issue #14は同時にCLOSED。マージ後のmain Actions run一覧も`[]`
- Release確認: `v1.1.0`を2026-07-15 15:40 JSTに公開。タグはmainのmerge commit `5ed97c1`を指し、URLは`https://github.com/kanan4gh/platform-harness/releases/tag/v1.1.0`。リリース後のmain Actions run一覧も`[]`
- Kiro CLI agent validate: 初回はログイン要求で停止。ログイン後の2026-07-15 12:34 JSTにエラーなしで完了
- 意図しない製品ファイル変更: なし
- fixtureで判明した差異: `.steering/example/`を含むため単純な全tasklist辞書順は実装の選択規則と一致しない。手順を日付接頭辞限定へ修正した
- Kiro CLI実機差異: 読み取り専用指示でも、未完了tasklistを受け入れ作業そのものと解釈し、関連steeringを追加readしてtaskを完了しようとした。writeは事前許可されていないため承認UIで停止し、変更前に拒否できた
- Kiro CLI実機差異: 最初のwrite拒否後も同じ変更を再要求した。「更新権限がない」は実装方針・アーキテクチャ・依存関係の変更ではないためルールBの適用対象外である。再試行が続く場合は対話セッションを中断し、agent promptと受け入れ手順を修正して再確認する
- Kiro CLI Stop実機: stdoutのreasonはUIに表示されず、blockがモデルの自動継続として現れた。状態カウンタは1から3へ進み、3回ガード後にfail-openした。明示的な変更禁止とStopの継続要求が衝突すると、モデルがwrite再試行やルールB誤用を行うため、最初の自動継続を観察した時点でwriteを拒否して`Ctrl+C`する
- Codex CLI Stop実機: feedbackはUI表示され、block後にモデルが自動継続した。smoke fixtureを実タスクとして完了し、sandbox内のtasklistを承認なしで更新した。Stop発火確認ではfeedback表示直後に`Ctrl+C`で中断し、fixtureをモデルに完了させない手順が必要
- Claude Code 2.1.207では`/agents` wizardが廃止されていたため、公式仕様に合わせて`@`候補または明示的実起動でcustom agentsを確認する手順へ更新した
- Claude Code Stop実機: feedback表示後も追加read・writeを行わず終了し、sentinelは未完了のまま保全された
- Claude Code読込実機: Read toolは指定ファイルを読んだが、H1をそのまま返す指示に対して`#`を省略したため、実読込と完全一致の指示遵守を分けて判定した
- Codex custom agents読込実機: 2 agentsとも実ファイル`# Your Project Name`に対して`# platform-harness`と回答したため、agent認識・起動は合格、実読込は不合格として分離した
- 後片付け: 対話型実機受け入れ完了後に一時cloneを破棄する
