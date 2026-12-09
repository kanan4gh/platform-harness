# 要求内容

## 概要

ステアリングの requirements・design を差分形式にし、永続文書の再掲をやめる（WP-F、ハーネス改善の波1の最初）。テンプレート・見本・検証の手順書を新しい形にそろえる。

- **関連Issue**: Refs https://github.com/kanan4gh/project-uroboros-neo/issues/68 (この WP 用の Issue は作らない指示のため、目的が最も近い既存の Issue を参照する。Closes にしない。PR 本文に「WP-F（ハーネス改善）」と書く)
- **使用ハーネス**: Claude Code
- **軽量パス**: 非適用

## パス判定（**通常パス・軽量パスのどちらでも必ず記載する**。基準の正は add-feature 手順のステップ4）

- [ ] 1. 既存パターンの踏襲のみで、新しいアーキテクチャ要素・新規依存を導入しない
- [ ] 2. 変更対象が3ファイル以下(テスト除く)
- [ ] 3. 対象文書の更新が不要
- [x] 4. データ形式・API契約の破壊的変更がない

**判定理由**:

- 基準1: 満たさない。ステアリングの文書の形（節の構成、PRD の ID による参照、ステアリングの中だけのキー）を新しく決める。新規依存はない
- 基準2: 満たさない。テスト以外の変更対象は計画時11ファイル: `docs/procedures/templates/{requirements,design,tasklist}.md`、`docs/procedures/{add-feature,steering,validate-implementation}.md`、`.claude/commands/add-feature.md`、`.kiro/agents/implementation-validator.md`、`.steering/example/{requirements,design,tasklist}.md`。段3・段4の指摘対応で3ファイル（`AGENTS.md`、`docs/procedures/review-docs.md`、`.kiro/agents/doc-reviewer.md`）が加わり14ファイル
- 基準3: 満たさない。テンプレートと手順書（add-feature・steering・validate-implementation）が定める書き方・検証の観点そのものを変える（記録例外に当たらない）
- 基準4: 満たす。steering_lint・steering_state が読む部分（必須ファイル、Issue URL、軽量パスの宣言行、tasklist の状態・振り返り）は変えない。旧形式のステアリングは引き続き有効で、検証もできる

## G3受け入れの要否判定

- **判定**: 不要
- **理由**: アダプタの変更は本文だけ（`.claude/commands/add-feature.md` の本文、`.kiro/agents/implementation-validator.md` の本文）。frontmatter・ファイル名・配置、`.claude/settings.json`、フック、MCP の有効化・許可は変えない。手順書の基準で「不要」に当たる

## 背景

方針（2026-12-07、石原さんの決定）は SSoT で、案1（差分形式）と案2（再掲を誘う節をテンプレートから削る）を採る。上位の実測では、task3b の R2' の requirements の53%、design の50%の行が永続文書と重なっていた。platform-harness の PR #66〜#73 では、変更行の46%がステアリングだった。前提の D（PR #78）で PRD の ID が、H（PR #79）で確認方法の「文書レビュー」が入った。

## 対象

- **要求の出どころ**: 依頼書（WP-F、2026-12-09。上位から石原さん経由）と Issue neo#68。platform-harness の PRD は空の雛形で、PRD の ID はない。そのため、条件はステアリングの中だけのキー（`S-AC`）で下に書く
- **対象の ID**: なし（PRD の ID がない作業）

## 範囲の差分

- **追加**: H で見つかった食い違い（テンプレートの確認方法の一覧が3区分のまま、基準3の一覧にスキルがない）を直す。依頼書の一覧になかった `.kiro/agents/implementation-validator.md` の本文（「実装対象の機能」を名指ししている）も直す
- **除外**: AGENTS.md のプロダクト固有層・技術スタック固有層・永続的ドキュメント一覧（E1・E2）、案3・案4、PRD のスキル（D で完了）、tasklist の状態・作業履歴・振り返りの仕組み、task3b、既存の日付付きステアリング、リリース
- **今回だけの条件**:
  - **S-AC1**: requirements・design のテンプレートが差分形式になり、再掲を誘う節がない（design.md の決定1・2の構成のとおり）
  - **S-AC2**: PRD の ID がない場合（ハーネス自身の作業、旧形式の PRD）の書き方が決まっていて、テンプレートか手順書の1か所に書かれている
  - **S-AC3**: validate-implementation.md が、新しい形で検証できる（旧形式のステアリングも検証できる）
  - **S-AC4**: 見本が新しい形になり、行数を旧見本と比べて記録している
  - **S-AC5**: テンプレートの確認方法の一覧と基準3の一覧が、手順書と食い違っていない
  - **S-AC6**: この WP 自身のステアリングを新しい形で書き、行数を基準値と比べて記録している
  - **S-AC7**: 文書の文言を固定するテストを新しく足していない（契約テストの基準に当たる変更があれば自動テストを含める）
  - **S-AC8**: G3 の要否を手順の基準で判定し、理由を記録している
  - **S-AC9**: ローカル品質ゲートが全緑（`--steering` を付けて）

## 確認方法

| キー | 確認方法 | 確かめること |
|---|---|---|
| S-AC1 | 文書レビュー | テンプレートの節が決定1・2のとおりで、永続文書の再掲を誘う節がないこと |
| S-AC2 | 文書レビュー | ID がない場合の書き方が requirements テンプレートの1か所にあり、PRD の ID と取り違えない形であること |
| S-AC3 | 文書レビュー | 観点1・2が新しい形（ID・キーごと、決定事項ごと）で判定でき、旧形式・軽量パスの読み方もあること |
| S-AC4 | 自動テスト + 文書レビュー | 自動テスト: 既存の `test_example_steering_follows_the_current_templates` が新しいテンプレートで通る。文書レビュー: 見本が新しい形の書き方の参考になる。行数は振り返りに記録 |
| S-AC5 | 文書レビュー | テンプレートが一覧を書き写さず、add-feature 手順ステップ4を参照していること |
| S-AC6 | 文書レビュー | この requirements・design が新しい形であること。行数は振り返りに記録 |
| S-AC7 | 自動テスト + 文書レビュー | 自動テスト: 品質ゲートが通る。文書レビュー: 差分に新しい文言固定のテストがないこと（既存テストの更新は可）。契約テストの基準の5規則のどれも変えないこと |
| S-AC8 | 文書レビュー | 上の G3 の判定が基準に照らして正しいこと |
| S-AC9 | 自動テスト | `uv run python3 scripts/local_quality_gate.py --steering 20261210-steering-diff-format` が全緑 |
