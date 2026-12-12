# 要求内容

> **差分形式で書く**: 永続文書(PRD・機能設計など)に書いてあることは書き写さず、ID と場所で参照する。ここに書くのは、ステアリングに固有の情報(パス判定・G3・確認方法)と、今回の範囲の差分だけである。

## 概要

派生の台帳(`docs/derived-projects.md`)で、project-uroboros-neo の凍結と project-ouroboros の除外を記録し、どの状態からでも凍結・置き換えで `excluded` にできる状態の規則を足す(WP-P3。台帳の更新)。

- **関連Issue**: https://github.com/kanan4gh/project-uroboros-neo/issues/68 (依頼書の指示で新しい Issue を作らない。neo の Issue の棚卸し(2026-12-13 に neo の Issue をすべて閉じた)のうち、閉じた Issue の1件を参照する。PR 本文に「WP-P3(台帳の更新)」と書く)
- **使用ハーネス**: Claude Code
- **軽量パス**: 非適用

## パス判定（**通常パス・軽量パスのどちらでも必ず記載する**。基準の正は add-feature 手順のステップ4）

- [x] 1. 既存パターンの踏襲のみで、新しいアーキテクチャ要素・新規依存を導入しない
- [x] 2. 変更対象が3ファイル以下(テスト除く)
- [ ] 3. 対象文書の更新が不要(対象文書の定義と記録例外の条件は、add-feature 手順ステップ4の基準3にある)
- [x] 4. データ形式・API契約の破壊的変更がない

**判定理由**（満たさない項目はその理由、記録例外を使った項目はその内容を書く）:

- 基準1: 満たす。台帳の文書だけを変える。スクリプト・テスト・依存・配布の仕組みは変えない
- 基準2: 満たす。1ファイル: `docs/derived-projects.md`(A・B の2行と、C の State の節)
- 基準3: 満たさない。台帳は `docs/` 直下の永続ドキュメントで対象文書に当たる。A・B の行の値の更新だけなら記録例外に当たりうるが、C で台帳が定める状態の遷移の規則(方針・条件そのもの)を変える。記録にとどまる更新と規則の変更が同じ変更に混在するため、記録例外は使えない
- 基準4: 満たす。台帳の列・分類値(Strategy・State の値の集合)・`Last source` の書式は変えない

## G3受け入れの要否判定

- **判定**: 不要
- **理由**: 変えるのは `docs/` の永続ドキュメント(台帳)だけである。スキル・エージェント・コマンドの定義メタデータ、ハーネス設定ファイル、フックは変えない。G3 が観察する対象(表示・実読込・承認境界・Stop 挙動)は変わらない(add-feature 手順ステップ4の「不要」の「`docs/` の永続ドキュメント…のみの変更」)。台帳は正典だけのファイルで配布物に入らない(`distribution/template-manifest.json` の `forbidden_paths`)

## 背景

依頼書(WP-P3、上位から 2026-12-13)による。石原さんは 2026-12-13 に neo を研究の記録として凍結すると決め、neo の開いていた Issue 12件を棚卸しして閉じ、残りを platform-harness の #90〜#93 へ移した(2026-12-13 に GitHub で確かめた: neo の開いた Issue は0件、#90〜#93 は開いている、neo は archive されていない)。あわせて、project-ouroboros を neo で置き換え済みとして扱うと決めた。この WP はリリースしない。

## 対象

- **要求の出どころ**: 依頼書(WP-P3)
- **対象の ID**: なし

## 範囲の差分

- **追加**: なし
- **除外**: 台帳のほかの行と冒頭(「台帳確認日」等)、「要判断」のほかの2行(dev-tasks2、platform-harness-engineering)、neo・project-ouroboros のリポジトリそのもの(README、archive)、手順書(`docs/procedures/derived-project-rollout.md` 等)、配布テンプレート。見つけた場合は直さずに記録する
- **今回だけの条件**:
  - **S-AC1**: neo の行が依頼書の A のとおりになっている(Strategy・State は `excluded`、Priority は `-`、`Last source` は `v1.7.0 / 5b858dc` のまま、`Last inspected` は 2026-12-13、Local caution は design.md の決定2のとおり、Decision は凍結の記録、Harness generation は `current-neutral` のまま)
  - **S-AC2**: project-ouroboros の行が依頼書の B のとおりになっている(Strategy・State は `excluded`、Decision は neo で置き換え済みで同期しない趣旨、`Last inspected` は design.md の決定3のとおり)
  - **S-AC3**: C の選択と理由が design.md にあり、選んだとおりに State の節の図と規則が直っている
  - **S-AC4**: 台帳の形の検査が通り、文言を固定するテストを新しく足していない(変更が契約テストの基準1〜5に当たらないことを確かめている)
  - **S-AC5**: 範囲外(ほかの行・冒頭・手順書)を変えていない
  - **S-AC6**: パス判定と G3 の判定を手順の基準で記録している
  - **S-AC7**: ローカル品質ゲートが `--steering` を付けて全緑

## 確認方法

キー(対象の ID または `S-AC`)ごとに確認方法を決める。区分と使える条件の正は add-feature 手順ステップ4の「受け入れ条件の確認方法」にある。「人の確認」の条件は承認後の実行を止めず、PR本文の「人の確認が必要な項目」でマージ前に人が確認する。

| キー | 確認方法 | 確かめること(条文は書き写さない) |
|---|---|---|
| S-AC1 | 自動テスト、文書レビュー | 台帳の形の検査(`tests/procedures/test_derived_project_rollout.py`。品質ゲートの pytest に含まれる)が通る。行の中身が依頼書の A と決定2どおりであること |
| S-AC2 | 自動テスト、文書レビュー | 同じ検査が通る。行の中身が依頼書の B と決定3どおりであること |
| S-AC3 | 文書レビュー | design.md の決定1と、State の節の図・規則が一致し、既存の規則(`on-hold`・`decision-required` の遷移、`synced` の意味)と食い違わないこと |
| S-AC4 | 自動テスト、文書レビュー | 検査が通ること。`git diff main -- tests/` が空であること。状態の規則の変更が契約テストの基準1〜5(承認ゲート・外部への書き込みの承認・秘密情報・ガード・外部自動化)に当たらないこと |
| S-AC5 | 文書レビュー | `git diff main -- docs/` が、台帳の neo・project-ouroboros の2行と State の節だけであること |
| S-AC6 | 文書レビュー | この requirements.md のパス判定と G3 判定が基準に合っていること |
| S-AC7 | 自動テスト | `uv run python3 scripts/local_quality_gate.py --steering 20261213-ledger-neo-freeze`(ステップ8で実行) |
