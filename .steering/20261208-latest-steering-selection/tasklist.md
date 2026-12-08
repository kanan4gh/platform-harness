# タスクリスト

## 作業状態

- **状態**: active
- **状態更新日時**: 2026-12-08T09:30:00+09:00
- **使用ハーネス**: Claude Code

## 作業履歴

_記録なし_

## タスク管理の原則

- `active`: 作業系列が継続中。未完了を許容する
- `paused`: 意図的な中断。有効な中断記録がある場合に未完了を許容する
- `complete`: 全タスクと振り返りが完了。未完了を許容しない
- 完了・技術的スキップは実態に合わせて即時記録する
- 「今日はここまで」はスキップではなく`scripts/steering_state.py pause`で記録する
- 最終品質ゲート、コミット、G3受け入れ記録、push、PRはチェックボックスにしない

### フェーズとadd-featureステップ

| フェーズ | 消化するステップ |
|---|---|
| 実装フェーズ（フェーズ1〜3） | ステップ5 |
| 4段検証 | ステップ6 |
| 振り返りとドキュメント更新 | ステップ7 |
| `complete`遷移・最終品質ゲート・PR | ステップ7終端・ステップ8（手順管理） |

---

## フェーズ1: 選択関数の一本化（実装フェーズ / ステップ5）

- [x] `steering_lint.select_latest_steering` を追加し、単体テストを書く(R2'・paused・複数未完了・状態の欄なし・不正な状態値・従来どおり・example 除外・tasklist なし・0件)
- [x] `find_latest_tasklist` と `resolve_completion_target`(latest)を切り替える
- [x] R2' の再現テストを追加する(lint CLI の `--require-complete` で G1 違反、`steering_state.py finish` の `--steering` なしで active が遷移)

## フェーズ2: フックの切り替え（実装フェーズ / ステップ5）

- [x] フックが `scripts/steering_lint.py` を読み込み、`select_latest_steering` と `find_incomplete_tasks` を使うように変える(独自の正規表現を削除する。fail-open を維持する)
- [x] フックのテストを追加する(R2' で current と /usr/bin/python3 の両方でリマインド、状態の欄なしの古い未完了では出さない、読み込みに失敗したら終了コード0で無出力、`steering_lint.py` の 3.9 構文検査、同じ関数への委譲)

## フェーズ3: 手順書の更新（実装フェーズ / ステップ5）

- [x] `docs/procedures/steering.md` の「最新」の記述を新しい規則に合わせ、complete からの resume では `--steering` を明示することを書く

## フェーズ4: 4段検証（ステップ6）

- [x] 段1: 静的検証
  - [x] `uv run pytest`(670 passed。/usr/bin/python3 の別プロセステストを含む)
  - [x] `uv run ruff check .`(E501 を1件修正して通過)
  - [x] `uv run basedpyright`(0 errors)
- [x] 段2: 実挙動検証(R2' の fixture で、修正後のフック(/usr/bin/python3)・`steering_state.py`・`steering_lint.py` を起動して観察する)
  - 観察(2026-12-08、scratchpad の R2' fixture。修正前の観察はステップ3で実施済み)
    - フック: /usr/bin/python3 で5回起動し、1〜4回目は無出力、5回目にリマインドの JSON を出力した。終了コードはすべて0(修正前は5回とも無出力)
    - `steering_lint.py --require-complete`(latest): `[G1] .steering/20261206-task-mvp/` で終了コード1(修正前は終了コード0)
    - `steering_state.py finish`(`--steering` なし): task-mvp を対象にした(未完了 → 振り返りなし → 補って成功、の順)。tech-stack-switch は変化なし(修正前は「completeからcompleteへは遷移できません」)
    - `.claude/settings.json` は差分なし(`git diff --stat` で確認)
  - 未確認: 実際の Claude Code セッションでのリマインドの注入(試した手段: なし。このセッションのフックは起動元(main のチェックアウト)の修正前のスクリプトが実行されるため、修正後の動作を観察できない。マージ後に人が確認する。PR 本文の「人の確認が必要な項目」に載せる)
- [ ] 段3: コードレビューと指摘対応
- [ ] 段4: スペック準拠検証と指摘対応

## フェーズ5: 振り返りとドキュメント更新（ステップ7）

- [ ] 永続ドキュメントの更新要否を判断し、必要な更新とレビューを完了
- [ ] README類の更新要否を判断し、必要なら更新
- [ ] 実装後の振り返りを記録
- [ ] 全テスト通過、lintエラーなし、リリース判断を記録

> 上の全チェック完了後、`python3 scripts/steering_state.py --steering 20261208-latest-steering-selection finish --harness "Claude Code"`で`complete`へ遷移する。その後、add-featureステップ8で最終品質ゲートを1回実行する。

---

## 実装後の振り返り

_ステップ7で記録する_
