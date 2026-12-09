# 要求内容

## 概要

AGENTS.md から「プロダクト固有層」と「永続的ドキュメント一覧」をなくし、ハーネスの内容(記憶層の運用・初回セットアップ)を汎用層と補足へ移す。依存する手順書・アダプタ・テスト・配布 manifest の変換を追従させる(波1の WP-E1)。

- **関連Issue**: https://github.com/kanan4gh/project-uroboros-neo/issues/68 (提案4「AGENTS.md の持ち主を分ける」。Refs で参照し、新しい Issue は作らない)
- **使用ハーネス**: Claude Code
- **軽量パス**: 非適用

## パス判定（**通常パス・軽量パスのどちらでも必ず記載する**。基準の正は add-feature 手順のステップ4）

- [x] 1. 既存パターンの踏襲のみで、新しいアーキテクチャ要素・新規依存を導入しない
- [ ] 2. 変更対象が3ファイル以下(テスト除く)
- [ ] 3. 対象文書の更新が不要(対象文書の定義と記録例外の条件は、add-feature 手順ステップ4の基準3にある)
- [x] 4. データ形式・API契約の破壊的変更がない

**判定理由**（満たさない項目はその理由、記録例外を使った項目はその内容を書く）:

- 基準1: 満たす。節の削除と移動、参照の追従だけで、新しい依存や仕組みは入れない(`docs/project/` の新しい規則も入れない。design.md 決定5)
- 基準2: 満たさない。テストを除いて12ファイル: `AGENTS.md`、`docs/procedures/add-feature.md`、`docs/procedures/validate-implementation.md`、`docs/procedures/derived-customization.md`、`docs/procedures/derived-project-rollout.md`、`docs/procedures/distill.md`、`docs/procedures/setup-project.md`、`docs/harness-guide.md`、`.claude/commands/setup-project.md`、`.claude/commands/add-feature.md`(段3の指摘で追加)、`.kiro/skills/setup-project/SKILL.md`、`distribution/template-manifest.json`(`transformations` の1件だけ)。テストは `tests/procedures/test_lightweight_path_criteria.py`、`test_derived_project_rollout.py`、`test_distill_procedure.py`、`test_derived_customization.py`
- 基準3: 満たさない。AGENTS.md の構成そのもの(層と節)と、基準3の「対象文書」の定義(手順書の方針)を変える。記録例外には当たらない
- 基準4: 満たす。AGENTS.md の見出しを読むコードはない(`scripts/` を確認。読むのは `test_lightweight_path_criteria.py` だけで、この作業で更新する)。配布 manifest の変換は、なくなる行を消す変換を1件消すだけで、形式は変えない

## G3受け入れの要否判定

- **判定**: 不要
- **理由**: アダプタで変えるのは `.claude/commands/setup-project.md`・`.claude/commands/add-feature.md`・`.kiro/skills/setup-project/SKILL.md` の本文の手順記述だけで、frontmatter・ファイル名・配置・`.claude/settings.json`・フックは変えない。add-feature ステップ4の「アダプタ本文の手順記述だけを書き換えた変更」に当たる

## 背景

依頼書(WP-E1、上位 kanan4gh)による。派生 task3b では、プロダクトの作業で AGENTS.md を書き換えた(R1' でプロダクト固有層に「プロダクト概要」7行、R1'b で技術スタック固有層の記入欄)。AGENTS.md をハーネスだけの文書にする2回のうち1回目で、技術スタック固有層は E2 で扱う。

## 対象

- **要求の出どころ**: Issue・依頼書(WP-E1 依頼書、2026-12-10)
- **対象の ID**: なし

## 範囲の差分

- **追加**:
  - AGENTS.md の `design.md` の説明(汎用層の2か所)を差分形式(決定事項)に合わせる(依頼書で E1 の範囲とされた56行と、同じ事実を書く「作業単位のドキュメント」の行)
  - 配布 manifest の `transformations` から、なくなる行(`derived-projects.md` の一覧の行)を消す変換を外す(残すと `replace_exact_once` が配布物の生成で失敗する)。`include_paths` とゾーンは変えない
  - setup-project の手順書とアダプタの「AGENTS.mdのカスタマイズ等」(なくなる初回セットアップ手順2を読む側)を追従させる
- **除外**: 技術スタック固有層、`tech-stack-switch.md`(30行の「文書一覧等の整合」の語を含む)、`test_tech_stack_neutrality.py`、設計スキルのガイド・テンプレート、manifest の `include_paths`、`docs/derived-projects.md` の中身、既存の派生の移行手順(E3)
- **今回だけの条件**:
  - **S-AC1**: AGENTS.md に「プロダクト固有層」と「永続的ドキュメント一覧」がなく、プロダクトの情報は永続的ドキュメントを指すだけになっている
  - **S-AC2**: 6文書の名前と置き場が AGENTS.md の1か所(汎用層の推奨セット)に書かれ、AGENTS.md の中のほかの箇所はそれを参照する
  - **S-AC3**: 基準3の「対象文書」が一覧なしで決まる定義になり、add-feature と validate-implementation で食い違わない
  - **S-AC4**: 派生が `docs/` に文書を1つ足しても、ハーネスのファイルを直さずにローカル品質ゲートが通る
  - **S-AC5**: 「プロダクト固有層」「永続的ドキュメント一覧」を参照していた手順書・アダプタ・テストが追従し、参照の残りが0(除外の範囲と、旧版のファイルの節名を事実として述べる箇所を除き、残すものは理由を記録する)。節を読む側の手順(setup-project 等)も追従している
  - **S-AC6**: AGENTS.md の `design.md` の説明が差分形式(決定事項)と合っている
  - **S-AC7**: 既存の派生の移行で要ることが、申し送りとして記録されている
  - **S-AC8**: 文書の文言を固定するテストを新しく足していない(既存のテストの更新・削除だけ)
  - **S-AC9**: G3 の要否を基準で判定し、理由を記録している
  - **S-AC10**: ローカル品質ゲート(`--steering` 付き)が全緑

## 確認方法

| キー | 確認方法 | 確かめること(条文は書き写さない) |
|---|---|---|
| S-AC1 | 文書レビュー | AGENTS.md の層の構成と、プロダクトの情報の置き場の記述 |
| S-AC2 | 文書レビュー | 推奨セットの節に名前と置き場があり、AGENTS.md の中に6文書を並べる箇所がほかにないこと |
| S-AC3 | 自動テスト、文書レビュー | `test_criterion3_names_the_documents_it_applies_to`(新しい定義に合わせて更新)。add-feature と validate-implementation の定義が同じ範囲を指すこと |
| S-AC4 | エージェントの実機操作 | 配布物を一時ディレクトリに生成し、`docs/` に文書を1つ足して `local_quality_gate.py` を実行し全緑を観察する。比較として、変更前の配布物では落ちることも観察する |
| S-AC5 | エージェントの実機操作、文書レビュー | `.steering`・`docs/ideas` を除く grep で参照の残りを数える。読む側の手順(setup-project、harness-guide、derived 系)の記述が整合すること |
| S-AC6 | 文書レビュー | AGENTS.md の `design.md` の説明とテンプレートの冒頭の注記 |
| S-AC7 | 文書レビュー | design.md「実装上の注意」の申し送りと、振り返りの記録 |
| S-AC8 | エージェントの実機操作 | `git diff main -- tests/` で、追加したテスト関数がないこと |
| S-AC9 | 文書レビュー | 上の「G3受け入れの要否判定」 |
| S-AC10 | 自動テスト | `uv run python3 scripts/local_quality_gate.py --steering 20261210-agents-md-product-layer` |
