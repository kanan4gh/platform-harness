# 要求内容

## 概要

project-uroboros-neo v0.8.0で実証したKiro IDE/CLIアダプタ、ローカル品質ゲート、外部有料自動化の再混入検査、3ハーネス共通の対話型受け入れ手順をplatform-harnessテンプレートへ一般化して展開する。

- **関連Issue**: https://github.com/kanan4gh/platform-harness/issues/14
- **使用ハーネス**: Codex

## 背景

platform-harness v1.0.0は、ハーネス中立コアとClaude Code / Codexアダプタまでを提供している。一方、派生プロジェクトproject-uroboros-neoでは次の改善を実装・検証済みである。

- Kiro IDE / CLIを第3ハーネスとして追加し、IDEとCLIのagent形式・Stop能力差をアダプタへ閉じ込めた
- GitHub Actionsを全員利用可能とはみなさず、ローカル品質ゲートを必須の正、Actionsを任意の手動補助経路とした
- 従量課金型または利用権限制約のあるLLM headless modeを標準受け入れから除外した
- 実行コードだけでなくREADME・手順・アダプタ文書も実行可能な「現行指示面」として再混入検査の対象にした
- Claude Code / Codex / KiroのUI・承認・Stop挙動を対話型セッションで記録する共通手順を整備した

これらは特定プロジェクトに限らないため、テンプレート利用者が最初から安全な既定と再現可能な検証経路を得られるようplatform-harnessへ環流する。

## ユースケースの軸

platform-harness利用者が、GitHub Actionsや従量課金型LLM headless modeの利用権限を持たなくても、Claude Code・Codex・Kiroから同じSDD成果物を扱い、ローカル検証と対話型実機受け入れを完了できる。

## 実装対象の機能

### 1. Kiro IDE / CLIアダプタ

- `.kiro/skills/`へsteering / add-feature / setup-project / review-docs / distillの薄いラッパを追加する
- Kiro IDE用Markdown agentとKiro CLI用JSON agentを追加する
- Kiro CLI Stopフックを中立`steering_lint.py`の判定共有方式で追加する
- Kiro IDEのStop block不可、CLIのblock可能という能力差と代替経路を文書化する
- Kiro CLIの既定資源継承と明示resourcesを重複させず、対応条件をバージョンと設定値の組で示す

### 2. ローカル品質ゲート

- pytest、ruff、basedpyright、steering lint、外部有料自動化lintを単一ローカル入口から実行する
- GitHub Actionsを既定無効・`workflow_dispatch`だけの任意ミラーへ変更する
- PRテンプレートにローカル品質ゲートの実行日時・結果と対話型受け入れ証跡欄を追加する
- Actions成功をPR完了の必須証拠にしない

### 3. 外部有料自動化の再混入防止

- 非対話LLM実行の禁止シグネチャと検査範囲をポリシーとして一元管理する
- 実行コード、設定、現行README、手順書、アダプタ文書を検査する
- Pythonのsubprocess文字列・引数配列・複数行配列・定数連結の代表ケースを検出する
- `.steering/`の過去記録は監査証跡として限定除外する
- テンプレート利用先が禁止シグネチャを変更・追加できる構造にする

### 4. 対話型実機受け入れ

- 自動検証できる構造・プロトコルと、人間が対話型セッションで確認するUI・承認・Stop挙動を分離する
- Claude Code / Codex / Kiro共通の受け入れ手順と記録テンプレートを追加する
- 実施日時、バージョン、設定値、IDE/CLI、操作、期待結果、実結果、証跡、判定、headless起動回数を記録する
- 受け入れfixtureは人が最小形を固定し、最新tasklist等の選択アルゴリズムに一致することを事前確認する
- 未観察項目を合格に含めず、合格・不合格・保留を分離する

### 5. フック状態と能力差の回帰検証

- 状態ファイル不存在と状態破損を区別し、破損時はfail-openとする
- 連続ブロックガードの初回・同内容連続・内容変更・破損をテストする
- ハーネスごとのイベント名ではなく、block / feedback / stdout等の能力で代替経路を決定する原則を永続ドキュメントへ追加する

## 受け入れ条件

### Kiroアダプタ

- [ ] `.kiro/`に5スキル、IDE用2 agents、CLI用`sdd.json`、CLI Stopフック、利用ガイドが存在する
- [ ] Kiro CLI agentはreadだけを事前許可し、write / shellを都度確認に保つ
- [ ] 既定継承されるAGENTS.md・skillsをresourcesへ重複登録しない
- [ ] Kiro IDEのStop block不可とローカル品質ゲートによる代替が明記されている
- [ ] Kiro構造テストとStopフックテストが合格する

### ローカル品質ゲート

- [ ] 単一ローカルコマンドでpytest、ruff、basedpyright、steering lint、外部有料自動化lintが実行される
- [ ] コマンド一覧がLLM CLI、GitHub API、ネットワークへアクセスしない
- [ ] Actions workflowは自動トリガーを持たず、既定無効・手動実行だけである
- [ ] Actionsを実行しなくても同じ静的検証を完了できる
- [ ] PRテンプレートがローカル検証と対話型証跡を要求する

### 再混入防止

- [ ] 禁止シグネチャと検査・除外範囲が一元定義されている
- [ ] 実行コードと現行指示面への禁止対象混入を非0終了で検出する
- [ ] shell文字列、引数配列、複数行配列、定数連結のテストがある
- [ ] ポリシー破損、読取失敗、Python構文解析失敗はfail-closedとなる
- [ ] `.steering/`の監査履歴は検査から除外される

### 対話型受け入れ

- [ ] 3ハーネス共通手順と記録テンプレートが存在する
- [ ] 表示・読込・実行・権限・Stopの確認段階が分離されている
- [ ] 禁止headless modeを標準受け入れに使わない規則がある
- [ ] テンプレート複製環境でClaude Code / Codex / Kiroの対話型受け入れ結果が記録される
- [ ] 未確認項目は保留または条件付き合格として明記される

## 成功指標

- platform-harnessを複製した利用者が、Actionsなしでローカル品質ゲートを1コマンド実行できる
- 標準の検証・受け入れ手順から従量課金型LLM headless modeが0回起動される
- Claude Code / Codex / Kiroの3ハーネスが同じAGENTS.md・procedures・`.steering/`成果物を利用できる
- 新規・既存を含む全pytest、ruff、basedpyright、steering lint、外部有料自動化lintが合格する
- project-uroboros-neoのプロジェクト固有値がテンプレートへ混入しない

## スコープ外

以下はこのフェーズでは実装しない。

- GitHub Actionsの課金設定、組織ポリシー、利用枠の変更
- Claude Code、Codex、Kiroの契約・請求設定の変更
- 利用先プロジェクト固有の禁止コマンドをすべて列挙すること
- Kiro IDEのランタイムに存在しないStop block能力の自作
- Kiro CLIの将来メジャーバージョンに対する互換性保証
- 過去の`.steering/`監査記録の削除・改ざん
- project-uroboros-neo固有のIssue URL、リポジトリ名、実機結果の移植
- distill手順の環流PR非重複検査・正典同期ルート（Issue #15の独立PRで扱う）

## 参照ドキュメント

- `docs/product-requirements.md` - テンプレート利用先が具体化するプロダクト要求
- `docs/functional-design.md` - テンプレート利用先が具体化する機能設計
- `docs/architecture.md` - テンプレート利用先が具体化する技術仕様
- `docs/development-guidelines.md` - テンプレート利用先が具体化する開発規約
- project-uroboros-neo `.steering/distill-20260715.md` - 環流候補9〜14
- project-uroboros-neo v0.8.0 - 実証済み移植元
