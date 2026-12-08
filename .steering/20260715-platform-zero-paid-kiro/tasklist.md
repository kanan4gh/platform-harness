# タスクリスト

## 🚨 タスク完全完了の原則

**このファイルの全タスクが完了するまで作業を継続すること**

### 必須ルール

- **全てのタスクを`[x]`にすること**
- 「時間の都合により別タスクとして実施予定」は禁止
- 「実装が複雑すぎるため後回し」は禁止
- 未完了タスク（`[ ]`）を残したまま作業を終了しない

### 実装可能なタスクのみを計画

- 計画段階で「実装可能なタスク」のみをリストアップ
- 「将来やるかもしれないタスク」は含めない
- 「検討中のタスク」は含めない

### タスクスキップが許可される唯一のケース

以下の技術的理由に該当する場合のみスキップ可能:

- 実装方針の変更により、機能自体が不要になった
- アーキテクチャ変更により、別の実装方法に置き換わった
- 依存関係の変更により、タスクが実行不可能になった

スキップ時は必ず理由を明記する。

```markdown
- [x] ~~タスク名~~（実装方針変更により不要: 具体的な技術的理由）
```

### タスクが大きすぎる場合

- タスクを小さなサブタスクに分割する
- 分割したサブタスクをこのファイルに追加する
- サブタスクを1つずつ完了させる

---

## フェーズ1: 実装準備と現状監査

- [x] `feature/platform-zero-paid-kiro`ブランチを作成する
- [x] mainとの差分と作業ツリーが意図した状態であることを確認する
- [x] project-uroboros-neo v0.8.0の移植対象ファイルを一覧化する
- [x] platform-harnessの利用者記入用永続ドキュメントがプレースホルダーであることを記録する
- [x] project-uroboros-neo固有のリポジトリ名、Issue URL、日付、実機結果を移植禁止値として一覧化する
- [x] 現行の実行可能コード・設定・テストにLLM headless自動起動経路がないことを再監査する
- [x] 現行README・手順・アダプタ文書に再利用可能なheadless実行指示がないことを再監査する
- [x] `.github/workflows/steering-lint.yml`の自動トリガーとGitHub上のworkflow状態を確認する
- [x] 自動起動の可能性がある場合は、対象と影響を提示してworkflow無効化のユーザー承認を得る
- [x] 承認された場合は実装PR作成前にGitHub上のworkflowを無効化し、状態を再確認する（`disabled_manually`）

> 2026-07-15監査: 実行可能コード・設定・テストにheadless自動起動経路はなし。`.claude/skills/development-guidelines/guides/process.md`に再利用可能なheadless検証説明が1件あり、更新対象とした。GitHub上の`steering-lint`はactiveで、直近PRに`pull_request`自動runが1件ある。移植禁止値は`project-uroboros-neo`、同リポジトリURL / Issue URL、2026-07-15の実機結果、移植元固有バージョンとした。

## フェーズ2: Kiro skills・agents・ガイドの追加

- [x] `.kiro/skills/steering/SKILL.md`を中立手順参照の薄いラッパとして追加する
- [x] `.kiro/skills/add-feature/SKILL.md`を中立手順参照の薄いラッパとして追加する
- [x] `.kiro/skills/setup-project/SKILL.md`を中立手順参照の薄いラッパとして追加する
- [x] `.kiro/skills/review-docs/SKILL.md`を中立手順参照の薄いラッパとして追加する
- [x] `.kiro/skills/distill/SKILL.md`を中立手順参照の薄いラッパとして追加する
- [x] Kiro IDE用`.kiro/agents/doc-reviewer.md`を読み取り専用agentとして追加する
- [x] Kiro IDE用`.kiro/agents/implementation-validator.md`を読み取り専用agentとして追加する
- [x] Kiro CLI用`.kiro/agents/sdd.json`を追加する
  - [x] `AGENTS.md`とskillsの既定継承をresourcesへ重複登録しない
  - [x] read / write / shell / subagentツールを定義する
  - [x] readだけを事前許可し、write / shellを都度確認に保つ
  - [x] Stopフック設定を追加する
- [x] `.kiro/README.md`をテンプレート中立な利用ガイドとして追加する
  - [x] 対応バージョンと必要設定を組で記載する
  - [x] Kiro IDEとCLIのagent形式差を記載する
  - [x] Kiro IDEのStop block不可と代替経路を記載する
  - [x] 対話型確認手順を記載し、headless実行を標準手順に含めない
  - [x] project-uroboros-neo固有の履歴・URL・実機結果を除去する

## フェーズ3: Kiro CLI Stopフックの追加

- [x] `.kiro/hooks/check_tasklist_complete.py`を追加する
  - [x] stdin JSONの`cwd`を基準にリポジトリを解決する
  - [x] `scripts/steering_lint.py`のtasklist判定ロジックを共有する
  - [x] 未完了時にKiro CLI形式のstdout block decisionを返す
  - [x] 完了時はblockせず終了する
- [x] `.kiro/hooks/state/.gitkeep`を追加する
- [x] 同じ未完了内容の連続ブロック状態を保存する
- [x] 3回目以降をfail-openとする連続ブロックガードを実装する
- [x] 未完了内容が変わった場合に連続回数をリセットする
- [x] 状態不存在を初期状態として扱う
- [x] 状態破損・読取不能・予期しない例外をfail-openで処理する
- [x] 状態ファイルへ秘密情報や不要な本文を保存しないことを確認する

## フェーズ4: Kiroアダプタの自動テスト

- [x] `tests/adapters/test_kiro_adapter.py`を追加する
  - [x] 5 skillsの存在と正典手順参照を検証する
  - [x] 2 IDE agentsの存在と読み取り専用設定を検証する
  - [x] CLI agentのresources非重複を検証する
  - [x] CLI agentのtoolsとread-only事前許可を検証する
  - [x] CLI Stopフック設定を検証する
  - [x] READMEの能力差・代替経路・headless禁止記述を検証する
- [x] `tests/hooks/test_check_tasklist_complete_kiro.py`を追加する
  - [x] stdin `cwd`とリポジトリ外実行を検証する
  - [x] 完了時と初回block時のstdout decisionを検証する
  - [x] 同内容連続と3回目fail-openを検証する
  - [x] 内容変更時のリセットを検証する
  - [x] 状態不存在と状態破損を検証する
  - [x] steering lint読込・実行例外のfail-openを検証する
- [x] `pyproject.toml`のruff対象へ`.kiro/hooks`を追加する
- [x] `pyproject.toml`のbasedpyright対象へ`.kiro/hooks`を追加する
- [x] Kiroアダプタ・Stopフックの追加テストを単独実行して合格させる

## フェーズ5: ローカル品質ゲートの追加

- [x] `scripts/local_quality_gate.py`を追加する
  - [x] pytest、ruff、basedpyright、steering lint、metered automation lintを固定順で定義する
  - [x] 引数配列と`shell=False`で子プロセスを起動する
  - [x] 最初の失敗で停止して検証名と終了コードを返す
  - [x] すべて成功した場合だけ0終了する
  - [x] LLM CLI、GitHub CLI/API、HTTPクライアント、ネットワーク処理を含めない
- [x] `tests/scripts/test_local_quality_gate.py`を追加する
  - [x] コマンドの内容と実行順を検証する
  - [x] shell不使用と外部サービス非依存を検証する
  - [x] 全成功、途中失敗、起動例外を検証する
- [x] ローカル品質ゲートの単体テストを実行して合格させる

## フェーズ6: 外部有料自動化lintの追加

- [x] `scripts/metered_automation_policy.json`をテンプレート中立な内容で追加する
  - [x] 禁止コマンドとheadless引数の組を定義する
  - [x] 実行コード・設定・現行指示面の検査範囲を定義する
  - [x] `.steering/`等の監査履歴と検査器自身の限定除外を定義する
  - [x] 利用先がシグネチャを追加できるJSON構造にする
- [x] `scripts/metered_automation_lint.py`を追加する
  - [x] 一般テキストの禁止指示を検出する
  - [x] Python ASTからshell文字列と引数配列を検出する
  - [x] 複数行配列と定数文字列連結を検出する
  - [x] policy破損・読取失敗・Python解析失敗をfail-closedにする
  - [x] 違反ファイル・位置・理由を表示して非0終了する
- [x] `tests/lint/test_metered_automation_lint.py`を追加する
  - [x] 許可される対話型実行と説明文を検証する
  - [x] shell文字列・引数配列・複数行配列・定数連結の違反を検証する
  - [x] README・手順・アダプタ文書の現行指示面を検証する
  - [x] `.steering/`等の限定除外を検証する
  - [x] policy破損・読取失敗・Python解析失敗を検証する
- [x] `docs/external-automation-policy.md`を追加する
  - [x] ローカル必須ゲートと任意外部自動化の境界を定義する
  - [x] 非対話LLM実行を標準検証から除外する規則を定義する
  - [x] 現行指示面と監査履歴の区別を定義する
  - [x] policyの拡張・例外追加手順を記載する
  - [x] 特定組織の料金・履歴・実機結果を含めない
- [x] 外部有料自動化lintの単体テストを実行して合格させる

## フェーズ7: workflow・PR・共通文書の更新

- [x] `.github/workflows/steering-lint.yml`から自動トリガーを除去する
- [x] workflowのトリガーを`workflow_dispatch`だけにする
- [x] workflowからローカル品質ゲートの単一入口を呼び出す
- [x] `tests/automation/test_workflow_structure.py`を追加する
  - [x] 自動トリガーが存在しないことを検証する
  - [x] `workflow_dispatch`だけが存在することを検証する
  - [x] ローカル品質ゲートと同じ入口を使うことを検証する
- [x] `.github/pull_request_template.md`を更新する
  - [x] ローカル品質ゲートの実施日時と結果の欄を追加する
  - [x] 必要な対話型受け入れ証跡の欄を追加する
  - [x] Actions成功を必須証拠としないことを明記する
- [x] `AGENTS.md`の品質ゲート記述をローカル必須・Actions任意へ更新する
- [x] `AGENTS.md`へKiroを含む3ハーネス併用規約を追加する
- [x] `AGENTS.md`へblock / feedback / stdoutの能力基準で代替経路を選ぶ原則を追加する
- [x] `docs/procedures/steering.md`の規律担保をローカル品質ゲート基準へ更新する
- [x] `docs/harness-guide.md`へKiroアダプタと3ハーネス比較を追加する
- [x] Claude Code / Codexのアダプタ文書にローカル品質ゲートと対話型受け入れへの参照を追加する
- [x] 利用者記入用の6永続ドキュメントがプレースホルダーのまま保たれていることを確認する
- [x] Issue #15のdistill非重複検査が差分へ混入していないことを確認する
- [x] workflow構造テストを実行して合格させる

## フェーズ8: 3ハーネス共通の対話型受け入れ手順

- [x] `docs/procedures/harness-acceptance.md`を追加する
  - [x] 自動構造検証と対話型実機検証の境界を定義する
  - [x] 表示・読込・実行・権限・Stopの確認段階を分離する
  - [x] fixtureを人が固定しtasklist選択条件を事前確認する手順を定義する
  - [x] Claude Code / Codex / Kiroの対話型起動手順を定義する
  - [x] LLM headless modeを標準受け入れに使わない規則を定義する
  - [x] 合格・不合格・保留・対象外の判定基準を定義する
- [x] `docs/procedures/templates/harness-acceptance-record.md`を追加する
  - [x] 日時・バージョン・設定・surfaceの記録欄を追加する
  - [x] 操作・期待結果・実結果・証跡・判定の記録欄を追加する
  - [x] headless起動回数の記録欄を追加する
- [x] 共通手順と記録テンプレートが特定リポジトリの固定値を含まないことを確認する

## フェーズ9: 自動品質チェックとテンプレート中立性監査

- [x] Kiroを含む全pytestを実行して合格させる
  - [x] `uv run pytest`（94件合格）
- [x] ruffを実行してエラーがないことを確認する
  - [x] `uv run ruff check .`
- [x] basedpyrightを実行してエラーがないことを確認する
  - [x] `uv run basedpyright`
- [x] steering lintを実行してエラーがないことを確認する（一時cloneの完了fixtureで合格）
  - [x] `uv run python3 scripts/steering_lint.py`
- [x] 外部有料自動化lintを実行して違反がないことを確認する
  - [x] `uv run python3 scripts/metered_automation_lint.py`
- [x] 単一ローカル品質ゲートを実行して全検証が合格することを確認する
  - [x] `uv run python3 scripts/local_quality_gate.py`
- [x] ローカル品質ゲートの実行日時・コマンド・結果を記録する（2026-07-15 12:28 JST、94 pytestを含む5検証合格）
- [x] ローカル品質ゲート実行中のLLM・GitHub・ネットワーク呼び出しが0件であることを確認する（コマンド構造テストで検証）
- [x] git差分からproject-uroboros-neo固有値の混入がないことを確認する
- [x] git差分から利用者記入用プレースホルダーの意図しない具体化がないことを確認する
- [x] git差分からIssue #14のスコープ外変更がないことを確認する

## フェーズ10: テンプレート複製環境での対話型実機受け入れ

- [x] feature branchの内容から一時的なテンプレート複製環境を作成する
- [x] fixtureのtasklistが各フックの選択条件に一致することを事前確認する
- [x] `.steering/20260715-platform-zero-paid-kiro/acceptance-record.md`を記録テンプレートから作成する
- [x] Claude CodeをIDEまたは対話型CLIで確認する
  - [x] 5 skillsの表示を確認する
  - [x] 2 agentsの表示または実起動を確認する
  - [x] 指定ファイルの実読込を確認する（Read実行は合格、H1の`#`省略は指示遵守差異として記録）
  - [x] read / write / shellの承認境界を確認する
  - [x] Stopフックのblockまたはfeedback挙動を確認する
- [x] CodexをIDEまたは対話型CLIで確認する
  - [x] 5 skillsの表示を確認する
  - [x] 2 custom agentsを対話型セッションから実起動できることを確認する
  - [x] 指定ファイルの実読込を確認する（2 custom agentsの回答が実ファイルと不一致のため不合格として記録）
  - [x] read / write / shellの承認境界を確認する
  - [x] Stopフックのblockまたはfeedback挙動を確認する（UIにblocked / feedback表示、継続後のfixture変更差異あり）
- [x] Kiro IDEを対話型セッションで確認する
  - [x] 5 skillsと2 agentsの表示を確認する
  - [x] 指定ファイルの実読込を確認する
  - [x] read / write / shellの承認UIを確認する
  - [x] Stop block不可とローカル品質ゲート代替を確認する
- [x] Kiro CLIを`sdd` agentの対話型セッションで確認する（条件付き合格: 権限境界とStopは合格、指示遵守とルールB誤用に差異あり）
  - [x] 5 skillsとagent contextを確認する
  - [x] 指定ファイルの実読込を確認する
  - [x] read事前許可とwrite / shell承認UIを確認する
  - [x] Stopフックのstdout block decisionを確認する（UI非表示、状態カウンタ増加と自動継続で確認）
- [x] 各項目を合格・不合格・保留・対象外に分類し、未観察項目を合格に含めない
- [x] 3ハーネスの標準受け入れでLLM headless modeが0回起動されたことを記録する
- [x] 実機結果が配布用README・手順テンプレートへ固定値として混入していないことを確認する
- [x] 受け入れで判明した実装不備を修正し、影響する自動テストと実機項目を再確認する
  - [x] Claude Codeの`/agents`廃止と3ハーネスのsentinel保全手順を構造テストで固定する（影響テスト8件合格）

## フェーズ11: 振り返り・PR・リリース

- [x] tasklistの全実装・検証タスクが完了していることを確認する
- [x] 下記「実装後の振り返り」を実績で更新する
- [x] リリース判断の前提条件と評価を実績で更新する
- [x] ローカル品質ゲートを最終実行して合格させる（2026-07-15 15:28 JST、96 testsを含む5検証合格）
- [x] コミット対象の差分を最終レビューする（受け入れ手順2件と構造テスト1件、`git diff --check`合格）
- [x] feature branchへコミットしてpushする（`206df64`を含む3コミット）
- [x] Issue #14を関連付けたPRを作成する（PR #16）
- [x] PR本文へローカル品質ゲートと対話型受け入れの証跡を記載する
- [x] PR作成によるGitHub Actions自動runが0件であることを確認する（run一覧`[]`、workflowは`disabled_manually`）
- [x] PRレビュー指摘を反映し、必要な検証を再実行する（追加指摘なしでユーザーがマージ）
- [x] ユーザーの確認後にPRをmainへマージする（PR #16、merge commit `5ed97c1`）
- [x] Issue #14がクローズされていることを確認し、未クローズならリリース前にクローズする（マージ連動でCLOSED）
- [x] mainのマージコミットと最新リリースタグを確認する（`5ed97c1`、最新`v1.0.0`）
- [x] リリース判断で確定したバージョンのGitHub Releaseを作成する（`v1.1.0`）
- [x] リリースタグ、リリースURL、Actions自動run 0件を確認する（タグは`5ed97c1`、公開Release、run一覧`[]`）
- [x] platform-harnessへの展開完了とIssue #15が次の独立作業であることを報告する

---

## 実装後の振り返り

### 実装完了日

2026-07-15

### 計画と実績の差分

**計画と異なった点**:

- Kiro CLIではStop reasonがUIに表示されず、自動継続と状態カウンタで発火を確認した。明示的な変更禁止とStopの継続要求が衝突するとwrite再試行とルールB誤用が起きたため、最初の継続で人が中断する手順へ変更した。
- CodexではStop feedback後にsentinelを実タスクとして完了したため、feedback直後に中断する手順へ変更した。custom agentsのREADME H1回答も実ファイルと不一致だったため、表示・起動と実読込を別判定にした。
- Claude Code 2.1.207では`/agents` wizardが廃止されていたため、`@`候補または明示的実起動による確認へ変更した。Stopはsentinelを保全して正常にfeedbackした。
- 実機差分を受け、3ハーネス共通でsentinelを人が管理する安全規則と構造テストを追加した。

**新たに必要になったタスク**:

- 受け入れfixtureの選択コマンドを日付接頭辞へ限定する修正を追加した。理由: `.steering/example/`が単純な辞書順では日付ディレクトリより後になり、表示上の確認対象と実装の選択対象が一致しなかったため。
- Claude Codeの現行subagent discoveryと3ハーネスのsentinel保全手順を固定する構造テストを追加した。

**技術的理由でスキップしたタスク**:

- なし。

### 学んだこと

**技術的な学び**:

- Stopフックの実装成立とモデルの指示遵守は別の受け入れ項目である。block / feedbackの観察後にモデルへ自己修復させるとfixtureが破壊され得る。
- skill / agentの「設定ファイル存在」「UI discovery」「実起動」「正しい実読込」は独立した証拠として扱う必要がある。
- ハーネスの承認境界は一様ではない。Codexはworkspace内writeをsandboxで許可し、Claude CodeとKiro IDE/CLIは変更操作に対話承認を表示した。

**プロセス上の改善点**:

- 受け入れfixtureは未完了検出だけでなく、完了後のsteering lintに必要な振り返り形式まで人が準備する。
- 実機確認でモデルへ求める回答は、後から決定論的に照合できる既知文字列を使用し、誤回答を「読込済み」と判定しない。

### 次回への改善提案

- Issue #15では今回追加したローカル品質ゲートと対話型受け入れ記録を正典同期の完了条件として再利用する。
- ハーネスのUIコマンドは廃止・変更され得るため、表示手順を固定コマンドだけに依存させず、実起動による代替経路を併記する。

### リリース判断

> Codexが評価・提案し、プロジェクトオーナーが最終決定する。

**前提条件の確認**:

- [x] 全テスト通過
- [x] リントエラーなし
- [x] ローカル品質ゲート通過
- [x] 必須の対話型受け入れ完了
- [x] リリースノートに記載すべき変更内容が整理されている

**評価**:

| 観点 | 評価 |
|---|---|
| 今回の変更はユーザーにとって価値のあるまとまりか | Kiro IDE/CLI対応、無償ローカル品質ゲート、有料自動化再混入防止を一体で提供する独立した機能単位 |
| 未解決の重大バグはないか | 実装・決定論的検証に重大バグなし。モデル固有の指示遵守差異は受け入れ記録と安全な中断手順で明示 |
| 適切なバージョン種別 | 最新`v1.0.0`に対する後方互換の機能追加なのでminor |

**提案**:

Issue #14のPRをマージしIssueをクローズした後、`v1.1.0`をリリースする。リリースノートにはKiro IDE/CLIアダプタ、ローカル品質ゲート、手動のみのActionsミラー、headless再混入lint、3ハーネス対話型受け入れ手順を記載する。
