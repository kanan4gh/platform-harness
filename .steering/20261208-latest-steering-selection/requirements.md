# 要求内容

## 概要

「最新のステアリング」の決め方を、ディレクトリ名の順から「未完了(active・paused)を優先する」規則へ直し、フック・`steering_state.py`(`--steering`なし)・ローカル品質ゲートの latest の3か所で、同じ関数を使う(WP-A1)。

- **関連Issue**: Refs https://github.com/kanan4gh/project-uroboros-neo/issues/62 (別リポジトリの Issue のため Closes ではなく Refs で参照する)
- **使用ハーネス**: Claude Code
- **軽量パス**: 非適用

## パス判定（**通常パス・軽量パスのどちらでも必ず記載する**。基準の正は add-feature 手順のステップ4）

- [ ] 1. 既存パターンの踏襲のみで、新しいアーキテクチャ要素・新規依存を導入しない
- [x] 2. 変更対象が3ファイル以下(テスト除く)
- [ ] 3. 対象文書の更新が不要
- [x] 4. データ形式・API契約の破壊的変更がない

**判定理由**:

- 基準1: **満たさない**。フック(`.claude/hooks/remind_tasklist_update.py`)が、`scripts/steering_lint.py` を実行時に読み込むという、新しい依存の向きを作る。これまでのフックは標準ライブラリだけで閉じていた
- 基準2: **満たす**。3ファイル。`scripts/steering_lint.py`、`.claude/hooks/remind_tasklist_update.py`、`docs/procedures/steering.md` である。`scripts/steering_state.py` と `scripts/local_quality_gate.py` は、`steering_lint` の関数を呼ぶだけなので変更しない
- 基準3: **満たさない**。`docs/procedures/steering.md` の「最新対象の選択は…名前順で行い」は、手順書が定める規則そのものである。これを変えるため、記録例外には当たらない
- 基準4: **満たす**。tasklist の形式と CLI の引数は変えない。ただし、`--steering` を省略したときの選ばれる対象(意味)は変わる。これは不具合の修正なので、破壊的変更とはみなさない(design.md「互換性」を参照)

結論: **通常パス**(基準1・3を満たさない)。

## G3受け入れの判定

**不要**と判定する。

- 変えるのは、フックの**スクリプト本文だけ**である。登録(`.claude/settings.json` のイベント・matcher・起動コマンド)、ファイル名、配置は変えない。`.claude/settings.json` は変更しない
- 判定の軸は、G3 の観察対象(スキル・エージェントの表示と実読込、承認境界、Stop 挙動)が変わるかどうかである。変更後も、フックは PostToolUse で文脈を足すだけで、終了コードは常に0である。4つの対象はどれも変わらない
- 前例: `20261129-remind-hook-fixes` も、同じフックの本文だけを変え、同じ理由で「不要」と判定した。そのときの「迷った点」(「フックの定義」にスクリプト本文が含まれるとも読める)は、今回も同じように当てはまる
- 実際のセッションでリマインドが注入されるかは、G3 とは別の受け入れ条件とし、「人の確認」で確かめる

## 背景

- 「最新」を、ディレクトリ名の順で選ぶ箇所が3つある。フックの `has_active_steering_work`(名前の降順の先頭)、`steering_lint.find_latest_tasklist`(`steering_state.resolve_tasklist` が `--steering` なしのときに使う)、`steering_lint.resolve_completion_target` の latest(ゲートを `--steering` なしで実行したときに使う)である
- 派生プロジェクト task3b の R2'(2026-12-06)で、同じ日付の `20261206-tech-stack-switch`(complete)と `20261206-task-mvp`(active)があった。名前の順では complete の方が後になるため、次の2つが起きた
  - フックのリマインドが一度も注入されなかった
  - `finish` が「completeからcompleteへは遷移できません」で失敗した
- 本 worktree で、修正前のコードを使って再現した(2026-12-08)
  - フック: /usr/bin/python3 で5回編集しても、何も出力しない
  - `steering_state.py finish`(`--steering` なし): 「completeからcompleteへは遷移できません」、終了コード1
  - `steering_lint.py --require-complete`(latest): **終了コード0**で通る。`--require-complete 20261206-task-mvp` を明示すると G1 違反になる。依頼書の推測4(ゲートの latest が active の未完了を見逃す)は、**事実だった**
- 正典の `.steering/` の現状(2026-12-08、本 worktree): 日付付きのディレクトリは22。同じ日付が複数ある日は8日で、最多は3つ(20260715・20260724・20260725)。状態の欄があるものは13で、すべて complete。状態の欄がないものは9で、どれも未完了が0である(依頼書の「最多8つ」「状態の欄なし16」と数が違う。数え方の違いとみられるため、記録にとどめる)

## ユースケースの軸

開発者とエージェントが、同じ日付に複数のステアリングを作っても、フック・状態遷移・品質ゲートが、作業中のステアリングを対象に選ぶ。

## 実装対象の機能

### 1. 「最新」の選択関数の一本化

- `scripts/steering_lint.py` に `select_latest_steering(project_root)` を置く。規則は次のとおりである
  - 対象は日付付きディレクトリだけである(`example/` 等は含めない)
  - tasklist で `active` か `paused` と宣言されたものがあれば、その中で名前が最大のもの
  - なければ、名前が最大のもの
- `find_latest_tasklist` と `resolve_completion_target` の latest は、この関数を使う

### 2. フックの共通関数化

- フックは、自分と同じチェックアウトにある `scripts/steering_lint.py` を読み込み、`select_latest_steering` で対象を選ぶ。対象の tasklist に未完了があればリマインドの対象とする
- 読み込みは `main()` の try の中で行い、失敗したときは何も出力せず、終了コード0にする(fail-open を維持する)

### 3. 手順書の記述の更新

- `docs/procedures/steering.md` の「最新」の記述(規律の担保、モード1の末尾)を、新しい規則に合わせる
- complete からの `resume`(最終ゲートの失敗後)では、`--steering` を明示することを定める

## 受け入れ条件

### 選択の規則

- [ ] 同じ日付に complete と active がある R2' の状況で、フック・`steering_state.py`(`--steering` なし)・ゲートの latest が、active の方を選ぶ。フックはリマインドを出し、`finish` は active の方を遷移させ、latest の完了検査は G1 違反で失敗する(確認方法: 自動テスト)
- [ ] 状態の欄がない古いステアリングは、優先の対象にならない。名前が小さい古い tasklist に未完了の行があっても、名前が大きい complete があれば、リマインドも誤った選択も起きない。active があれば active が選ばれる(確認方法: 自動テスト)
- [ ] 3つの箇所の選び方が、`select_latest_steering` の1つの関数にまとまっている(確認方法: 自動テスト(フックが同じ関数を呼ぶことの検査)と段3のレビュー)
- [ ] 日付ごとにステアリングが1つの場合の、既存のテストがすべて通る(確認方法: 自動テスト)

### フックの制約

- [ ] フックが /usr/bin/python3(3.9)で動く。読み込みに失敗したときと例外のときは、終了コード0で何も出さない。`.claude/settings.json` は変更しない(確認方法: 自動テスト、エージェントの実機操作)

### 品質と観察

- [ ] ローカル品質ゲート(`--steering 20261208-latest-steering-selection`)が全緑(確認方法: 自動テスト)
- [ ] 実際の Claude Code セッションで、同じ日付のステアリングが2つ(complete と active)あるとき、リマインドが注入される(確認方法: 人の確認。このセッションでは修正前のフックが動くため、マージ後に人が確かめる。段2では、修正後のフックを別プロセスで起動して観察する)

## 成功指標

- 同じ日付の complete と active で、3つの箇所が同じ対象(active)を選ぶ

## スコープ外

- 手順書・アダプタの `finish` / `pause` に `--steering` の明示を義務づけること(add-feature.md・`.claude/commands/`・Codex / Kiro のラッパの変更。アダプタの構成は他の WP の範囲のため)
- manifest、AGENTS.md、.gitignore、テンプレート、アダプタの構成、`.claude/settings.json`
- リリース(v1.10.0 にまとめる)

## 参照ドキュメント

- `docs/procedures/steering.md` - steering 手順
- `docs/procedures/add-feature.md` - add-feature 手順
- `.steering/20261129-remind-hook-fixes/` - フックの前回の修正(G3 判定の前例)
