# 要求内容

## 概要

WP-P20 として、v1.14.0 のリリース・配布と task3b への同期で見つかった不備4点を小さく直し、派生台帳の task3b の行を更新する。

- **関連Issue**: https://github.com/kanan4gh/platform-harness/issues/93 （新しい Issue は作らず `Refs #93` で参照する。共通手順の `Closes` は使わない）

## G3受け入れの要否判定

- **G3受け入れ**: 不要: スキル・エージェント・コマンドの定義メタデータ、権限・フックの登録と実装、MCP の有効化・許可を変えない。変えるのはゲートのスクリプト、そのテスト、手順書、台帳だけである。

## 背景

ゲートが表示する tree は PR の内容との照合に使うが、`git add` と同じ秒・同じ長さの書き換えがあると実際とずれる。手順書の3点は、配布と同期の実施中に取り違えや見落としの原因になった。

## 対象

- **要求の出どころ**: WP-P20 依頼書、Issue #93、v1.14.0 のリリースの報告書、task3b の同期の報告書
- **対象の ID**: なし
- **分岐元**: `770e3dd422d1c3a76c1d5c80074630b88335f33e`（着手時の origin/main と一致）

## 範囲の差分

- **追加**: `scripts/local_quality_gate.py`、`scripts/tests/test_local_quality_gate.py`、`docs/procedures/derived-project-rollout.md`、`docs/procedures/template-distribution.md`、`docs/procedures/harness-acceptance.md`、`docs/derived-projects.md` の6ファイル
- **除外**: ゲートの検査項目、`pyproject.toml`、`uv.lock`、フック、権限、アダプタ、配布の一覧。同期 CLI の要約の表示、task3b の古い記述、手順の短縮、レビューの範囲、リリース、マージ、Issue の操作。ほかの不備は直さず報告書に書く
- **今回だけの条件**:
  - **S-AC1**: 足したテストが、直す前のコードで落ち、直した後に通る（通常の index と split index の両方）
  - **S-AC2**: `uv run pytest scripts/tests` がすべて成功する
  - **S-AC3**: 3つの手順書が design.md の文案どおりで、リンクと参照先が実在する。文字数の前後を示す
  - **S-AC4**: 台帳は task3b の1行だけが変わり、値が GitHub の実物と合う
  - **S-AC5**: `--steering` を付けた最終ゲートがすべて成功し、終了コードが0で、ログの tree と PR の先頭の `HEAD^{tree}` が一致する
  - **S-AC6**: 従量課金型 headless mode と GitHub Actions の起動が0件である

## 確認方法

| キー | 確認方法 | 確かめること |
|---|---|---|
| S-AC1 | 自動テスト | 足したテストを、`copyfile` に戻したコードと直した後のコードで動かす |
| S-AC2 | 自動テスト | ログの全文と終了コードを残す |
| S-AC3 | 文書レビュー、エージェントの実機操作 | 段4で文案・参照先を確かめ、`wc -m` で前後を数える |
| S-AC4 | エージェントの実機操作 | 差分が1行であることと、main の先頭・PR #13・`source_tag`・ワークフローの状態を見る |
| S-AC5 | エージェントの実機操作 | 最終ゲートのログと PR の先頭を照合する |
| S-AC6 | エージェントの実機操作 | platform-harness の Actions の実行履歴を見る |
