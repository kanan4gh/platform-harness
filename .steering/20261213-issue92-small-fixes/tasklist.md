# タスクリスト

## 作業状態

- **状態**: active
- **状態更新日時**: 2026-12-13T08:40:00+09:00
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

チェックボックスは、消化するステップごとに排他的に分割する。ステップ5の実装ループが消化するのは実装フェーズだけである。

| フェーズ | 消化するステップ |
|---|---|
| 実装フェーズ（フェーズ1〜3） | ステップ5 |
| 4段検証 | ステップ6 |
| 振り返りとドキュメント更新 | ステップ7 |
| `complete`遷移・最終品質ゲート・PR | ステップ7終端・ステップ8（手順管理） |

技術的理由でタスクが不要になった場合だけ、取り消し線と具体的理由を付けて完了扱いにする。時間や難易度を理由に使わない。

## 8件の対応表

| # | 不備(要約) | 対応 | 直した場所 / 直さない理由 | 決定 |
|---|---|---|---|---|
| 1 | PRD の優先度とタスクの重要度の区別が、用語集のスキルにしかない | 直す | `.claude/skills/prd-writing/SKILL.md` の「3. 優先順位の明確化」 | design.md 決定1 |
| 2 | README.md を製品向けに書き換える時期がない | 直す | `docs/procedures/add-feature.md` の「プロダクトの道具の導入」の表 | 決定2 |
| 3 | 設計スキルの例が TypeScript と CLI だけ。PR テンプレートの例が配布物と別 | 一部を直す | PR テンプレート: `.claude/skills/development-guidelines/template.md`、`guides/process.md` を参照に。Web GUI の例: やらない(6スキルに対で足す大きな変更になる。PR 本文に理由を明記し、Closes #92 で閉じる。決定3) | 決定3 |
| 4 | `.playwright-mcp/` が `.gitignore` にない | 直す | `.gitignore`(変換なし) | 決定4 |
| 5 | 公開記録の置き場が template-distribution.md にない | 直す | `docs/procedures/template-distribution.md` の「公開記録」、`docs/procedures/derived-project-rollout.md` のフェーズ0の項目6、`distribution/template-manifest.json` の変換 | 決定5 |
| 6 | 実行bitの照合が空振りしている | 直す | `docs/procedures/template-distribution.md` の生成後の検証の項目4と公開記録の書式 | 決定6 |
| 7 | basedpyright がフックを型検査していない | 直す | `pyproject.toml` の `[tool.basedpyright]` | 決定7 |
| 8 | 文字コードの失敗でフックのリマインドが消える | 直す(再現済み) | `.claude/hooks/remind_tasklist_update.py` の `main` | 決定8 |

---

## フェーズ1: 設定とコード（実装フェーズ / ステップ5）

- [x] 項目7: `pyproject.toml` の basedpyright に `exclude` を明示し、存在しない `include` を外す
  - [x] `tests/lint/test_type_check_scope.py` を足す(設定が `.claude/hooks` を対象から外さないこと、`include` が存在すること)
    - 元の設定では3件とも落ち、`exclude` に `**/.*` を戻すとフックの検査が落ちることを確かめた
  - [x] `uv run basedpyright --verbose` の対象のファイル数と型のエラーの数を記録する
    - 前: `Auto-excluding **/.*`、`Found 31 source files`、0 errors
    - 後: `Auto-excluding` の行なし、`Found 33 source files`(+1 は `.claude/hooks/remind_tasklist_update.py`、+1 は新しいテスト `tests/lint/test_type_check_scope.py`)、0 errors。型のエラーは出なかったため、フックは変えていない
- [x] 項目8: フックの JSON を ASCII で出力する
  - [x] `tests/hooks/test_remind_tasklist_update.py` に、`PYTHONIOENCODING=ascii` でリマインドが出るテストを足す(直す前に落ちることを確かめる)
    - 直す前は4件(現在の Python と /usr/bin/python3 × ascii・latin-1)とも落ち、直した後は通った
- [x] 項目4: `.gitignore` に `.playwright-mcp/` を足す
  - [x] `tests/lint/test_tool_output_ignored.py` を足す(元の .gitignore で1件落ちることを確かめた)

## フェーズ2: 手順書と配布の変換（実装フェーズ / ステップ5）

- [x] 項目5: template-distribution.md の「公開記録」に置き場を書き、rollout のフェーズ0の項目6を参照に改める
  - [x] manifest に rollout の参照の変換を足し、既存の検査の対象に `docs/procedures/template-distribution.md` を足す
- [x] 項目6: template-distribution.md の生成後の検証の項目4と公開記録の書式に、実行bitのファイルの件数を足す
- [x] 項目2: add-feature 手順の「プロダクトの道具の導入」の表に README.md の行を足す

## フェーズ3: スキル（実装フェーズ / ステップ5）

- [x] 項目1: prd-writing の SKILL.md の「優先順位の明確化」に、重要度との区別と用語集のスキルへの参照を足す
- [x] 項目3: development-guidelines の template.md と guides/process.md の PR テンプレートの例を、`.github/pull_request_template.md` への参照に置き換える
- [x] 新しい2つのテストを manifest の `include_paths` に足す(計画で明示していなかった追加タスク。配布物は exact allowlist で、足さないと派生に届かない。計画の「派生への影響」はハーネスゾーンのテストとして派生で検出する前提だった)
- [x] 配布物を一時ディレクトリに生成し、変換の後の rollout・`.gitignore`・`pyproject.toml` に矛盾がないことを確かめる
  - scratchpad の clone に仮の tag を付けて生成した。rollout の項目6は正典の URL へのリンクになり、`docs/procedures/template-distribution.md` は配布物にない。`.gitignore` の末尾に `.playwright-mcp/`、pyproject は正典と同じ。実行bitのファイルは0件
  - 生成物を Git に初期化して `local_quality_gate.py` を実行: 6検査とも合格(pytest 337 passed、basedpyright は `Found 20 source files`・0 errors で `Auto-excluding` なし、チェックサムは比較87ファイルで同一)

## フェーズ4: 4段検証（ステップ6）

- [ ] 段1: 静的検証
  - [ ] `uv run pytest`
  - [ ] `uv run ruff check .`
  - [ ] `uv run basedpyright`
- [ ] 段2: 実挙動検証
- [ ] 段3: コードレビューと指摘対応
- [ ] 段4: スペック準拠検証と指摘対応

## フェーズ5: 振り返りとドキュメント更新（ステップ7）

- [ ] 永続ドキュメントの更新要否を判断し、必要な更新とレビューを完了
- [ ] README類の更新要否を判断し、必要なら更新
- [ ] 派生への影響(リリースノートの材料)をまとめる
- [ ] 実装後の振り返りを記録
- [ ] 全テスト通過、lintエラーなし、リリース判断を記録

> 上の全チェック完了後、`python3 scripts/steering_state.py finish --harness "Claude Code"`で`complete`へ遷移する。その後、add-featureステップ8で最終品質ゲートを1回実行する。ゲート失敗時は`resume`で`active`へ戻し、修正・再検証・振り返り更新・`complete`遷移をやり直す。

---

## 実装後の振り返り

### 実装完了日

{YYYY-MM-DD}

### 計画と実績の差分

**計画と異なった点**:

- {差分と理由}

**新たに必要になったタスク**:

- {追加タスクと理由}

**技術的理由でスキップしたタスク**:

- {該当なし、またはタスク名・理由・代替}

### 学んだこと

**技術的な学び**:

- {技術的知見}

**プロセス上の改善点**:

- {プロセス上の知見}

### 次回への改善提案

- {改善提案}

### リリース判断

| 観点 | 評価 |
|---|---|
| ユーザー価値のあるまとまりか | {Yes / No / 保留} |
| 未解決の重大バグ | {なし / あり: 内容} |
| 適切なバージョン種別 | {MAJOR / MINOR / PATCH / リリース不要} |

**提案**:

{リリース提案と理由}
