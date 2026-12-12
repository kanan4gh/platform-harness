# 要求内容

> **差分形式で書く**: 永続文書(PRD・機能設計など)に書いてあることは書き写さず、ID と場所で参照する。ここに書くのは、ステアリングに固有の情報(パス判定・G3・確認方法)と、今回の範囲の差分だけである。

## 概要

Issue #92 にまとめた、テンプレート・スキル・手順書・設定・フックの小さな不備8件を、1つのステアリングで扱う(WP-P4)。8件それぞれの直し方、または「直さない」の理由は、design.md の決定と tasklist.md の対応表で管理する。

- **関連Issue**: https://github.com/kanan4gh/platform-harness/issues/92
- **使用ハーネス**: Claude Code
- **軽量パス**: 非適用

## パス判定（**通常パス・軽量パスのどちらでも必ず記載する**。基準の正は add-feature 手順のステップ4）

- [x] 1. 既存パターンの踏襲のみで、新しいアーキテクチャ要素・新規依存を導入しない
- [ ] 2. 変更対象が3ファイル以下(テスト除く)
- [ ] 3. 対象文書の更新が不要(対象文書の定義と記録例外の条件は、add-feature 手順ステップ4の基準3にある)
- [x] 4. データ形式・API契約の破壊的変更がない

**判定理由**（満たさない項目はその理由、記録例外を使った項目はその内容を書く）:

- 基準1: 満たす。新しい依存、レイヤー、仕組みは入れない。配布の変換は既存の `replace_exact_once` を1件足すだけ。basedpyright の `exclude` は既存の設定項目
- 基準2: 満たさない。テストを除いて10ファイル
  - 項目1: `.claude/skills/prd-writing/SKILL.md`
  - 項目2: `docs/procedures/add-feature.md`
  - 項目3: `.claude/skills/development-guidelines/template.md`、`.claude/skills/development-guidelines/guides/process.md`
  - 項目4: `.gitignore`
  - 項目5・6: `docs/procedures/template-distribution.md`、`docs/procedures/derived-project-rollout.md`、`distribution/template-manifest.json`
  - 項目7: `pyproject.toml`
  - 項目8: `.claude/hooks/remind_tasklist_update.py`
  - テスト: `tests/hooks/test_remind_tasklist_update.py`(変更)、`tests/lint/test_type_check_scope.py`(新規)、`tests/lint/test_tool_output_ignored.py`(新規)、`tests/distribution/test_template_distribution.py`(既存の検査に対象を1つ足す)
- 基準3: 満たさない。スキル(prd-writing・development-guidelines)と手順書(add-feature・template-distribution・derived-project-rollout)が定める指針・手順そのものを変える(優先度の区別、README の書き換えの時期、公開記録の置き場、実行bitの照合の扱い)。記録例外には当たらない
- 基準4: 満たす。公開記録の書式、manifest のスキーマ、フックの出力の形(JSON。復号した後の内容)は変えない

## G3受け入れの要否判定

- **判定**: 不要
- **理由**: 変えるのは、スキルと手順書の本文(手順の記述)、`pyproject.toml` の型検査の設定、`.gitignore`、フックの出力の書き方である。
  - スキルは本文だけを変え、frontmatter・ファイル名・配置は変えない
  - `pyproject.toml` の型検査の設定は、add-feature 手順ステップ4の「不要」に挙がる「品質ゲートが検証する開発ツールの設定」に当たる
  - フック(項目8)は、`.claude/settings.json` の登録を変えない。実装の変更は、JSON の非ASCII文字を `\uXXXX` で書くことだけである。Claude Code が JSON として読んだ後の `additionalContext` の文字列は同じで、非強制のリマインドのままである。G3 が観察する対象(表示・実読込・承認境界・Stop 挙動)は変わらないため、基準の「登録が同じで、それ以外の実装だけを変えた場合」に当たり「不要」
  - `.claude/settings.json`、権限、MCP の有効化・許可は変えない

## 背景

依頼書(WP-P4、上位から 2026-12-13)による。project-uroboros-neo の凍結(2026-12-13)に伴い、neo の Issue #67 に残っていた8件が #92 へ移された。#92 の本文に、各項目の事実と根拠(v1.11.1 / 126c001 で確認)がある。7(型検査の穴)と5(公開記録の置き場)は、#92 自身が先に直す価値があるとしている。

計画の時点(main 39f7e59)で、実物を次のように確かめた。

- 7: `uv run basedpyright --verbose` は `Auto-excluding **/.*` と表示し、対象は31ファイル。`exclude` を明示すると32ファイル(1件増えたのは `.claude/hooks/remind_tasklist_update.py`)で、型のエラーは0。ただし、`include` にある `.codex/hooks` と `.kiro/hooks` は存在しないため、自動除外をやめると basedpyright が終了コード3(設定の誤り)で終わる
- 8: `PYTHONIOENCODING` を `ascii`・`latin-1`・`cp1252` にしてフックを起動すると、5回目の編集でも出力が空になり(終了コード0、stderr 空)、リマインドが消える。現在の Python と `/usr/bin/python3` の両方で再現した
- 4: `.gitignore` に配布時の変換はない(`distribution/template-manifest.json` の `transformations` に `.gitignore` の項目はない)
- 5: 継続更新の公開記録は、release ごとの Issue(#74・#80・#87・#89。題名「Template distribution record: vX.Y.Z」)にある

## 対象

- **要求の出どころ**: Issue #92・依頼書(WP-P4)
- **対象の ID**: なし

## 範囲の差分

- **追加**: なし
- **除外**: #90・#91・#93 の内容、7 で型のエラーが出た場合のフックの設計の見直し、台帳(`docs/derived-projects.md`)、配布テンプレートの変更、リリース、派生プロジェクトの変更。見つけた場合は直さずに記録する
- **今回だけの条件**:
  - **S-AC1**: 8件それぞれについて、直した場所、または「直さない」と決めた理由が tasklist.md の対応表にある
  - **S-AC2**(項目1): PRD のスキルの優先度を書く節に、優先度と重要度(データの属性)の区別が1か所で示され、区別の指針の正として用語集のスキルを参照している
  - **S-AC3**(項目2): README.md を製品向けに書き換える時期が、手順書の1か所に書かれている
  - **S-AC4**(項目3): 設計スキルの PR テンプレートの例が、配布物の `.github/pull_request_template.md` への参照になっている(写しがない)
  - **S-AC5**(項目4): `.playwright-mcp/` 以下が git に無視され、`.claude/` の管理対象は無視されない
  - **S-AC6**(項目5): template-distribution.md の公開記録の節に、置き場(release ごとの Issue と題名の形)が書かれ、derived-project-rollout.md はそれを参照して題名の形を書かない。配布物の版の rollout は、配布されない template-distribution.md をパスで参照しない
  - **S-AC7**(項目6): 実行bitの照合の扱いが、design.md の決定のとおりに template-distribution.md にある
  - **S-AC8**(項目7): `uv run basedpyright --verbose` の対象のファイル数に `.claude/hooks` のフックが入り(計画の時点で 31 → 32。実装の後は、新しいテスト1件も加わって 33)、型のエラーが0。設定がフックを対象から外さないことを確かめるテストがある
  - **S-AC9**(項目8): 標準出力の文字コードが日本語を扱えない環境でも、フックがリマインドを出す。それを確かめるテストがある
  - **S-AC10**: 同じ事実を2か所に書いていない(5 の題名の形、3 の PR テンプレート、1 の区別の指針)。文書の文言を固定するテストを新しく足していない
  - **S-AC11**: 配布物の版(変換の後)でも矛盾がない
  - **S-AC12**: 派生への影響(とくに7)を、リリースノートの材料として tasklist.md にまとめている
  - **S-AC13**: パス判定と G3 の判定を、手順の基準で記録している
  - **S-AC14**: ローカル品質ゲートが `--steering` を付けて全緑

## 確認方法

キー(対象の ID または `S-AC`)ごとに確認方法を決める。区分と使える条件の正は add-feature 手順ステップ4の「受け入れ条件の確認方法」にある。「人の確認」の条件は承認後の実行を止めず、PR本文の「人の確認が必要な項目」でマージ前に人が確認する。

| キー | 確認方法 | 確かめること(条文は書き写さない) |
|---|---|---|
| S-AC1 | 文書レビュー | tasklist.md の対応表が8行あり、各行に場所または理由があること |
| S-AC2 | 文書レビュー | prd-writing の SKILL.md の「優先順位の明確化」の節の記述と、用語集のスキルの guide.md の重要度・優先度の例が食い違わないこと |
| S-AC3 | 文書レビュー | add-feature 手順の「プロダクトの道具の導入」の表の README.md の行。setup-project 手順・harness-guide・derived-customization の README.md の扱い(Preserve、書き換えてよい)と食い違わないこと |
| S-AC4 | 文書レビュー | development-guidelines の template.md と guides/process.md に、PR テンプレートの本文の写しがないこと。SKILL.md のチェックリストの「PRテンプレートが用意されている」と食い違わないこと |
| S-AC5 | 自動テスト | `tests/lint/test_tool_output_ignored.py`(`git check-ignore --no-index` で判定) |
| S-AC6 | 自動テスト、文書レビュー | 既存の `test_real_manifest_removes_references_to_canonical_only_documents` に `docs/procedures/template-distribution.md` を足して、変換の後の rollout にパスの参照が残らないこと。文書レビューで、2つの手順書の記述が1か所にまとまっていること |
| S-AC7 | 文書レビュー | template-distribution.md の生成後の検証・初回公開・継続更新の実行bitの照合と、公開記録の書式が食い違わないこと |
| S-AC8 | 自動テスト | `tests/lint/test_type_check_scope.py`(`pyproject.toml` の設定を読む)。`uv run basedpyright --verbose` の `Found N source files` の数を tasklist.md に記録する |
| S-AC9 | 自動テスト | `tests/hooks/test_remind_tasklist_update.py` に、`PYTHONIOENCODING=ascii` でフックを別プロセスで起動し、5回目の編集でリマインドが出ることを確かめるテストを足す |
| S-AC10 | 文書レビュー | 3つの事実の記述箇所が1か所であること。`git diff main -- tests/` に文言を固定するテストがないこと |
| S-AC11 | 自動テスト | 実物の manifest で変換をかける既存のテスト(`tests/distribution/test_template_distribution.py`)が通ること |
| S-AC12 | 文書レビュー | tasklist.md の「派生への影響」の節 |
| S-AC13 | 文書レビュー | この requirements.md のパス判定と G3 判定が基準に合っていること |
| S-AC14 | 自動テスト | `uv run python3 scripts/local_quality_gate.py --steering 20261213-issue92-small-fixes`(ステップ8で実行) |
