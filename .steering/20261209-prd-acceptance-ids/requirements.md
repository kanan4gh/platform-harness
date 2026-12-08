# 要求内容

## 概要

PRD のスキル（`.claude/skills/prd-writing/`）のテンプレートと説明に、受け入れ条件と非機能要件の安定した ID の形と、ID の安定性の規則を入れる。受け入れ条件の正である PRD を、ステアリングやテストから ID で参照できるようにする（WP-D、ハーネス改善。後続の F（ステアリングの差分形式）の前提）。

- **関連Issue**: Refs https://github.com/kanan4gh/project-uroboros-neo/issues/68 (提案2「PRD の受け入れ条件に、安定した ID を付ける」。別リポジトリの Issue のため、この WP 用の Issue は作らない指示。Closes にしない)
- **使用ハーネス**: Claude Code
- **軽量パス**: 非適用

## パス判定（**通常パス・軽量パスのどちらでも必ず記載する**。基準の正は add-feature 手順のステップ4）

- [ ] 1. 既存パターンの踏襲のみで、新しいアーキテクチャ要素・新規依存を導入しない
- [x] 2. 変更対象が3ファイル以下(テスト除く)
- [ ] 3. 対象文書(`AGENTS.md` とハーネスアダプタの規範記述・AGENTS.md プロダクト固有層が列挙する永続ドキュメント・`docs/procedures/` の手順書とテンプレート)の更新が不要
- [x] 4. データ形式・API契約の破壊的変更がない

**判定理由**（満たさない項目はその理由、記録例外を使った項目はその内容を書く）:

- 基準1: 満たさない。PRD に、いまない ID の体系（機能の ID、受け入れ条件の ID、非機能要件の ID）と、その安定性の規則を新しく入れる。新規依存はないが、既存パターンの踏襲ではなく、形を選ぶ設計判断がある
- 基準2: 満たす。テストを除いて2ファイル（`.claude/skills/prd-writing/SKILL.md`、`.claude/skills/prd-writing/template.md`）。ステアリングの記録は数えない
- 基準3: 満たさない。prd-writing スキルは Claude のアダプタにあり、Codex・Kiro の setup-project スキルも読む、PRD の書き方の正である（基準3の「ハーネスアダプタの規範記述(… 等)」に当たると判断した）。変更は PRD の書式そのもの（方針の変更）で、記録例外に当たらない
- 基準4: 満たす。PRD を機械で読むスクリプトはない。ID のない既存の PRD は、文書として引き続き有効で、壊れる利用者がいない（派生の PRD の移行は E3・R-M で扱う）

結論: 通常パス（基準1・3を満たさない）。

## G3受け入れの要否

- **判定: 不要**
- 変えるのは `.claude/skills/prd-writing/SKILL.md` の本文と `template.md` だけで、SKILL.md の frontmatter（name・description・allowed-tools）、ファイル名、配置は変えない。`.claude/settings.json`、フック、`.agents/`・`.kiro/` のアダプタも変えない。G3 が観察する対象（スキルの表示と実読込、承認境界、Stop 挙動）は変わらない。基準の「コマンド・スキル本文の手順記述だけを書き換えた変更」に当たる

## 背景

- 改善の方針（2026-12-07 決定）: SSoT（1つの事実＝1か所）。受け入れ条件の正は PRD である
- いまの PRD の受け入れ条件には ID がない。そのため、ステアリングの requirements.md が条件の文を書き写し、独自の番号を付けている
- 実害の例（派生 task3b の R2'、2026-12-06）: PRD の受け入れ条件（4機能×4つ）に ID がないため、ステアリング（`.steering/20261206-task-mvp/requirements.md`）が A1〜A4・L1〜L4・C1〜C4・S1〜S4 の番号を独自に付け、アプリのテストのコメントがその番号を参照している（例: `tests/app/unit/test_app_config.py` の「(S4)」）。番号の正が、PRD ではなく1回限りのステアリングにあり、次の機能で別の番号を付けると参照が壊れる
- D は F（ステアリングの requirements が、条件を書き写さず PRD の ID で参照する形）の前提である

## ユースケースの軸

PRD を書く人（setup-project を進めるエージェントと人）が、受け入れ条件と非機能要件に、機能の追加・削除や並べ替えで変わらない ID を付けられ、ステアリングやテストがその ID で PRD の条件を参照できる。

## 実装対象の機能

### 1. テンプレートに ID を入れる（`template.md`）
- 機能の見出しに機能の ID（`F1` 等）を付ける（コア機能と Post-MVP の機能の両方）
- 受け入れ条件を、チェックボックスから、ID 付きの箇条書き（`- **F1-AC1**: …`）にする
- 非機能要件の各項目に ID（`NFR-1` 等）を付ける
- 規則は書かず、SKILL.md の該当節を参照する注記（HTML コメント）だけを置く

### 2. 説明に ID の形と安定性の規則を書く（`SKILL.md`）
- 「4. 機能要件」に節「受け入れ条件の ID」（実装時に「PRD の ID」へ改名。design.md 参照）を新設し、ID の形と安定性の規則をここ1か所に書く
- 「4. 機能要件」のフォーマット例、「5. 非機能要件」の例、チェックポイントを、新しい形に合わせ、規則は上の節を参照する

## 受け入れ条件

各条件に確認方法を付記する(add-feature 手順のステップ4)。区分は **自動テスト** / **エージェントの実機操作** / **人の確認** のいずれか(複数可)。「人の確認」の条件は承認後の実行を止めず、PR本文の「人の確認が必要な項目」でマージ前に人が確認する。

### ID の形と規則
- [ ] PRD のスキルのテンプレート（`template.md`）と説明（`SKILL.md`）に、受け入れ条件・非機能要件の ID の形が入っている(確認方法: エージェントの実機操作(段2で差分を読む) / 段4の doc-reviewer と implementation-validator)
- [ ] 安定性の規則は SKILL.md の1か所にあり、テンプレートと SKILL.md のほかの箇所は、その節を参照するだけになっている(確認方法: エージェントの実機操作(段2で規則の文を grep し、記述が1か所であることを確かめる) / 段4のレビュー)

### 実際の PRD への当てはめ
- [ ] task3b の `docs/product-requirements.md` の1〜2機能（読むだけ）を新しいテンプレートの形で書き直した例を作り、ID の付き方と読みやすさの所見を tasklist に記録している。例はリポジトリに残さない（スクラッチパッドに置く）。task3b は変更しない(確認方法: エージェントの実機操作(段2で例を作り、task3b の `git status` が変化しないことを確かめる) / 人の確認(読みやすさの判断。例を PR 本文に載せる))

### 範囲の保持
- [ ] Codex・Kiro の setup-project のスキル（`.agents/skills/setup-project/SKILL.md`、`.kiro/skills/setup-project/SKILL.md`）が、同じ `.claude/skills/prd-writing/` を読む構成のままで、変更されていない(確認方法: エージェントの実機操作(段2で `git diff --stat main` を確かめる) / 自動テスト(既存の `test_setup_project_procedure.py`))
- [ ] 文書の文言を固定するテストを新しく足していない(確認方法: エージェントの実機操作(段2で `tests/` の差分がないことを確かめる))
- [ ] G3 の要否を手順の基準で判定し、理由を記録している(確認方法: エージェントの実機操作(本 requirements.md の「G3受け入れの要否」。段4で確かめる))
- [ ] ローカル品質ゲートが `--steering` を付けて全緑(確認方法: 自動テスト(ステップ8の最終ゲート))

## 成功指標

- task3b の受け入れ条件を新しい形で書いたとき、ステアリングやテストのコメントが付けていた独自の番号（A1・S4 等）が、PRD の ID で置き換えられる
- 規則を読んだ人が、条件の追加・削除・並べ替え・機能の改名のそれぞれで、どの ID を使うかを迷わずに決められる

## スコープ外

以下はこのフェーズでは実装しません:

- ステアリングのテンプレート（`docs/procedures/templates/`）と見本（`.steering/example/`）の変更（F）
- 参照する側の手順書（`docs/procedures/add-feature.md`、`docs/procedures/validate-implementation.md`、`docs/procedures/setup-project.md`）の変更（F・H）
- `AGENTS.md`（E1）、`distribution/template-manifest.json`（B で完了済み）、`.claude/settings.json`
- 正典の `docs/product-requirements.md`（プロジェクトゾーンの雛形）
- 既存の派生プロジェクトの PRD の移行手順（E3・R-M）
- ID の一意性などを機械で検査する lint（J）と、文書の文言を固定する新しいテスト
- 成功指標（KPI）への ID（測定の指標で、受け入れ条件ではないため）
- task3b の変更、リリース（後で v1.10.0 にまとめる）

## 参照ドキュメント

- `.claude/skills/prd-writing/SKILL.md`・`template.md` - PRD のスキル（変更対象）
- `docs/procedures/setup-project.md` - PRD を作る手順（ステップ1）
- `docs/procedures/add-feature.md`・`docs/procedures/validate-implementation.md` - 受け入れ条件を参照する側（変更しない）
- `/Users/akiraishihara/aiwork/task3b/docs/product-requirements.md` - 当てはめの対象（読むだけ）
