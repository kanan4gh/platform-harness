# 設計

## 設計方針

project-uroboros-neo v0.8.0で実証済みの実装を参照実装とし、platform-harnessへ次の4層として一般化する。

1. **ハーネス中立コア**: `AGENTS.md`、`docs/procedures/`、`.steering/`成果物、共通lint
2. **ハーネスアダプタ**: Claude Code、Codex、Kiro固有のエントリポイント・agent・Stopフック
3. **決定論的ローカル検証**: LLM、GitHub API、ネットワークを呼ばない単一品質ゲート
4. **対話型実機受け入れ**: 自動化できないUI・権限・Stop挙動を人が観察して記録する手順

ローカル品質ゲートを必須の正とし、GitHub Actionsは同じゲートを明示操作で実行できる任意ミラーに限定する。LLM headless modeは標準検証・標準受け入れから除外する。

## 全体構成

```text
                  ┌─────────────────────────────┐
                  │ AGENTS.md / procedures /    │
                  │ steering_lint / .steering   │
                  └──────────────┬──────────────┘
                                 │ 共通成果物・判定
             ┌───────────────────┼───────────────────┐
             │                   │                   │
      Claude Code             Codex               Kiro
      adapter                 adapter        IDE / CLI adapter
             └───────────────────┼───────────────────┘
                                 │
                  ┌──────────────┴──────────────┐
                  │                             │
        local_quality_gate.py       対話型実機受け入れ手順
        必須・決定論的・無通信       UI/権限/Stopを人が記録
                  │
        workflow_dispatchのみの
        任意Actionsミラー
```

## 移植と一般化の境界

### 移植元

- project-uroboros-neo v0.8.0のKiroアダプタ、ローカル品質ゲート、従量課金型自動化lint、受け入れ手順、関連テストを参照する
- 実証済みのファイル名と判定方式は、不要な差分を増やさない範囲で維持する

### platform-harness向けの変換

| 移植元 | platform-harnessでの扱い |
|---|---|
| `.kiro/`のskills、agents、Stopフック | 手順書を参照する薄いアダプタとして移植する |
| `.kiro/README.md` | 固有の受け入れ履歴、日付、Issue URLを除去し、利用条件と確認手順だけを残す |
| `scripts/local_quality_gate.py` | 決定論的な共通入口として移植する |
| `scripts/metered_automation_lint.py`とpolicy | 実証済み名称を維持し、検査対象・例外をテンプレート中立にする |
| `docs/procedures/harness-acceptance.md`と記録テンプレート | 3ハーネス共通手順として一般化する |
| 有料自動化の監査文書 | 過去の監査結果を持ち込まず、一般規則を`docs/external-automation-policy.md`へ記載する |
| project-uroboros-neoの永続ドキュメント | 移植しない。platform-harnessの利用者記入用プレースホルダーを保持する |
| project-uroboros-neoの`.steering/` | 移植しない。受け入れ記録は今回の作業記録にだけ保存する |

platform-harness自身のリポジトリ名、Issue #14、実施日時、実機バージョンは今回のステアリング・受け入れ記録には記載できるが、配布テンプレートには固定値として埋め込まない。配布文書の例示URLには`OWNER/REPO`等の置換可能な値を使う。

## Kiroアダプタ

### ディレクトリ構成

```text
.kiro/
├── README.md
├── agents/
│   ├── doc-reviewer.md
│   ├── implementation-validator.md
│   └── sdd.json
├── hooks/
│   ├── check_tasklist_complete.py
│   └── state/
│       └── .gitkeep
└── skills/
    ├── add-feature/SKILL.md
    ├── distill/SKILL.md
    ├── review-docs/SKILL.md
    ├── setup-project/SKILL.md
    └── steering/SKILL.md
```

### skillsとagents

- 5スキルは`docs/procedures/`の正典を読む薄いラッパとし、手順を複製しない
- Kiro IDE用の2 agentsはMarkdown形式で、文書レビューと実装検証の読み取り専用用途に限定する
- Kiro CLI用`sdd.json`はread / write / shell / subagentを利用可能にするが、事前許可はreadだけとする
- Kiro CLIが既定継承する`AGENTS.md`とskillsを`resources`へ重複登録しない
- 対応条件はKiroのバージョンだけでなく、skills認識設定等の必要設定と組にしてREADMEへ記載する

### Stopフック

Kiro CLI Stopフックは独自のtasklist判定を持たず、`scripts/steering_lint.py`の判定関数を共有する。

- stdin JSONの`cwd`を基準に対象リポジトリを解決する
- 未完了タスクがある場合はKiro CLIのstdout block decisionを返す
- 同じ未完了一覧による連続ブロックは状態ファイルで数え、3回目以降はfail-openとして終了を許可する
- 未完了内容が変わった場合は連続回数をリセットする
- 状態ファイルが存在しない場合は初期状態として扱う
- JSON破損、読取不能、予期しない例外では作業を閉じ込めないようfail-openとする

Kiro IDEには同等のStop block能力がないため、存在しない能力を自作せず、tasklistの随時更新とローカル品質ゲートを代替経路にする。

## ローカル品質ゲート

### 単一入口

`uv run python3 scripts/local_quality_gate.py`を標準入口とし、プロジェクト指定のPython 3.12で次を固定順に実行する。

1. `uv run pytest`
2. `uv run ruff check .`
3. `uv run basedpyright`
4. `uv run python3 scripts/steering_lint.py`
5. `uv run python3 scripts/metered_automation_lint.py`

各コマンドは引数配列と`subprocess.run(..., shell=False)`で起動する。LLM CLI、GitHub CLI/API、HTTPクライアント、外部ネットワークをコマンド一覧へ含めない。最初の失敗で非0終了し、失敗した検証名を表示する。

`pyproject.toml`のruff / basedpyright対象へ`.kiro/hooks`を追加し、3ハーネスのPythonフックを同じ品質基準で検査する。

### GitHub Actions

`.github/workflows/steering-lint.yml`は自動トリガーを削除し、`workflow_dispatch`だけを持つ任意ミラーへ変更する。workflow内ではローカル品質ゲートと同じ入口を呼ぶ。

現在のmainに自動`pull_request`トリガーがあるため、実装PRを作る前にリポジトリ設定上のworkflow状態を読み取り確認する。課金起動の可能性が残る場合、ユーザーの明示承認を得てGitHub上で無効化してからPRを作成する。新workflowも既定無効を維持し、利用者が明示的に有効化・手動起動した場合だけ動作させる。

`.github/pull_request_template.md`には、ローカル品質ゲートの実施日時・結果、必要な対話型受け入れの証跡、Actionsを必須証拠としない旨を追加する。

## 外部有料自動化の再混入防止

### ポリシー

`scripts/metered_automation_policy.json`へ次を一元定義する。

- 禁止するコマンドとheadless引数の組
- 検査対象となる実行コード、設定、現行README、手順、アダプタ文書
- 監査履歴や検査器自身など、根拠のある除外対象

初期ポリシーは`claude -p`等の既知の非対話LLM起動を含む。利用先プロジェクトは同じJSONへシグネチャを追加できる。

### 検査方式

`scripts/metered_automation_lint.py`は、一般テキスト検査とPython AST検査を組み合わせる。

- shell文字列
- subprocess等の引数配列
- 複数行の引数配列
- 定数文字列の連結
- README、手順書、アダプタ文書にある現行の実行指示

ポリシー破損、対象読取失敗、Python構文解析失敗は見逃しを避けるためfail-closedとする。`.steering/`、過去の調査メモ、検査器・policy・専用テストは、禁止文字列そのものを監査・検証する必要があるため限定除外する。除外はディレクトリ全体を無目的に広げず、policyで明示する。

一般規則、禁止理由、例外の追加方法、履歴と現行指示面の区別は`docs/external-automation-policy.md`へ記載する。特定組織の料金や過去の実行結果は記載しない。

## 対話型実機受け入れ

### 自動検証との分離

自動テストはファイル構造、設定、プロトコル出力、コマンド一覧を検証する。次はランタイムとUIに依存するため、`docs/procedures/harness-acceptance.md`に従い人が対話型セッションで確認する。

- skills / agentsの表示
- 指定ファイルの実読込
- コマンドの実行可否
- read / write / shellの承認UI
- Stop時のblock / feedback / stdout挙動

表示されたこと、読み込まれたこと、実行されたことを別の確認項目として扱い、推測で合格にしない。

### fixtureと記録

- feature branchの内容から`/private/tmp`等へテンプレート複製環境を作る
- 人が最小fixtureを作成し、各フックが選ぶtasklistの条件に一致することを事前確認する
- Claude Code、Codex、KiroをIDEまたは対話型CLIで起動する
- `docs/procedures/templates/harness-acceptance-record.md`の形式で日時、バージョン、設定、操作、期待結果、実結果、証跡、判定、headless起動回数を記録する
- 未観察項目は「保留」、能力が存在しない項目は理由付きの「対象外」または条件付き合格とし、合格へ混ぜない
- 標準受け入れからLLM headless modeを起動せず、3ハーネス合計の起動回数が0であることを記録する

今回の実機記録は`.steering/20260715-platform-zero-paid-kiro/acceptance-record.md`へ保存し、配布用テンプレートには実測結果を残さない。

## テスト設計

### Kiro構造テスト

`tests/adapters/test_kiro_adapter.py`で次を確認する。

- 5 skills、2 IDE agents、CLI agent、README、Stopフックの存在
- skillが正典手順を参照する薄いラッパであること
- CLI agentのresources重複がないこと
- readだけが事前許可され、write / shellが都度確認であること
- Stopフックと権限設定が維持されること

### Kiro Stopフックテスト

`tests/hooks/test_check_tasklist_complete_kiro.py`でstdin `cwd`、stdout decision、完了時、初回block、同内容連続、内容変更、状態不存在、状態破損、lint例外、リポジトリ外実行を確認する。

### 品質ゲート・workflowテスト

- `tests/scripts/test_local_quality_gate.py`: コマンド順、無通信、成功、途中失敗、例外を確認する
- `tests/automation/test_workflow_structure.py`: 自動トリガーがなく`workflow_dispatch`だけであること、共通入口を利用することを確認する

### 再混入lintテスト

`tests/lint/test_metered_automation_lint.py`で許可例、shell文字列、引数配列、複数行配列、定数連結、現行指示面、除外履歴、policy破損、読取失敗、構文解析失敗を確認する。

既存テストを含めpytest、ruff、basedpyright、steering lint、metered automation lintをすべて合格させる。新しい外部依存パッケージは追加しない。

## 主な変更対象

```text
.kiro/**
.github/pull_request_template.md
.github/workflows/steering-lint.yml
AGENTS.md
docs/harness-guide.md
docs/external-automation-policy.md
docs/procedures/steering.md
docs/procedures/harness-acceptance.md
docs/procedures/templates/harness-acceptance-record.md
pyproject.toml
scripts/local_quality_gate.py
scripts/metered_automation_lint.py
scripts/metered_automation_policy.json
tests/adapters/test_kiro_adapter.py
tests/hooks/test_check_tasklist_complete_kiro.py
tests/automation/test_workflow_structure.py
tests/lint/test_metered_automation_lint.py
tests/scripts/test_local_quality_gate.py
```

必要に応じてClaude Code / Codexのadapter READMEやprocess guideを更新するが、手順本文をadapter側へ複製しない。`docs/product-requirements.md`、`docs/functional-design.md`、`docs/architecture.md`、`docs/repository-structure.md`、`docs/development-guidelines.md`、`docs/glossary.md`の利用者記入用プレースホルダーは上書きしない。

## 実装順序

1. requirements / design / tasklist承認後にfeature branchを作成する
2. mainのActions状態と有料headless起動経路を読み取り監査する
3. KiroアダプタとStopフックを一般化して追加する
4. ローカル品質ゲートと再混入lintを追加する
5. 構造・単体・統合テストを追加し、既存テストと合わせて検証する
6. 共通手順、adapterガイド、PRテンプレート、workflowを更新する
7. ローカル品質ゲートを通す
8. テンプレート複製環境で3ハーネスの対話型受け入れを行い、結果を記録する
9. 振り返り、差分監査、PR作成、レビュー、マージ、リリースを行う

GitHub上のworkflow無効化・有効化やリリースなど外部状態を変更する操作は、実施直前に対象と影響を示してユーザー承認を得る。

## エラー処理の原則

| 対象 | 方針 | 理由 |
|---|---|---|
| 対話型Stopフックの内部異常 | fail-open | エージェントを終了不能にしないため |
| steering lintの規律違反 | fail-closed | 未完了作業の見逃しを防ぐため |
| ローカル品質ゲートの子検証失敗 | fail-closed | 必須検証の欠落を防ぐため |
| 外部有料自動化lintのpolicy・読取・解析異常 | fail-closed | 禁止経路の見逃しを防ぐため |
| 実機で未観察の項目 | 保留 | 推測による合格を防ぐため |

## セキュリティ・コスト設計

- 標準検証はローカルかつ決定論的に完結させる
- 外部通信、GitHub API、LLM CLIを品質ゲートから呼び出さない
- Actionsは自動起動させず、利用権限と費用を確認した利用者だけが手動実行する
- Claude Code / Codex / Kiroの受け入れは対話型セッションだけを使う
- adapter設定はreadだけを事前許可し、write / shellは人の承認境界を維持する
- 状態ファイルには未完了内容の識別に必要な最小情報だけを保存し、秘密情報を記録しない

## 独立PRとの境界

Issue #15で扱うdistillのPR非重複検査・正典同期ルートは本変更へ含めない。Issue #14のPRはKiro、ローカル品質ゲート、外部有料自動化lint、対話型受け入れに限定し、独立してレビュー・ロールバックできる状態を保つ。
