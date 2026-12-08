# タスクリスト

## 作業状態

- **状態**: active
- **状態更新日時**: 2026-12-09T06:48:08+09:00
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
| 実装フェーズ（フェーズ1〜N） | ステップ5 |
| 4段検証 | ステップ6 |
| 振り返りとドキュメント更新 | ステップ7 |
| `complete`遷移・最終品質ゲート・PR | ステップ7終端・ステップ8（手順管理） |

技術的理由でタスクが不要になった場合だけ、取り消し線と具体的理由を付けて完了扱いにする。時間や難易度を理由に使わない。

---

## フェーズ1: 確認方法と基準3の手順書（実装フェーズ / ステップ5）

- [x] `docs/procedures/add-feature.md`: 基準3の対象文書にスキルを別項目で明示する
- [x] `docs/procedures/add-feature.md`: ステップ4の4に「文書レビュー」の区分（条件・判定する段・実行者）と、契約テストの基準・文言固定テストを増やさない規則を書く
- [x] `docs/procedures/add-feature.md`: 軽量パスの縮約と段4のレビュー対象を、基準3の対象文書と「文書レビュー」に合わせる
- [x] `docs/procedures/review-docs.md`: 種別に手順書等を足し、段4から呼ばれた場合の「文書レビュー」条件の合否報告を書く
- [x] `docs/procedures/validate-implementation.md`: 基準3の写しにスキルを足す

## フェーズ2: アダプタの写し（実装フェーズ / ステップ5）

- [x] `.claude/commands/add-feature.md`: ステップ4の4・軽量パスの縮約・段4の doc-reviewer の起動条件を手順書と同じ内容にする
- [x] `.agents/skills/add-feature/SKILL.md`・`.kiro/skills/add-feature/SKILL.md`: 段4のレビュー条件を対象文書に合わせる（本文だけ。frontmatter は変えない）

## フェーズ3: テストの整理（実装フェーズ / ステップ5）

- [x] D3 の5件を削除する（補助関数 `outfit_manifest` は、残すテスト `test_procedure_requires_local_and_interactive_validation_without_paid_automation` が使うため残す。計画の「使われなくなる補助関数」は誤り）
- [x] B2・B5 の扱いのため、manifest の `required_paths` に3件、`forbidden_paths` に2件を足す
- [x] B2・B5 のテストと、使われなくなる補助・定数を削除する（B1・B3・B4・B6 は残す）
  - 使われなくなった定数は `test_tech_stack_neutrality.py` の `THIS_TEST` だけ（`test_derived_customization.py` の `THIS_TEST`・`include_paths()` はほかのテストが使う）。両ファイルの docstring の「配布しない」の説明を、`forbidden_paths` と `required_paths` による担保に更新した
  - 手順書に足した外部自動化ポリシーへのパス参照（`docs/external-automation-policy.md`）が、外してよい配布物の表の参照元の検査（`test_external_policy_row_names_references_outside_the_two_procedures`）で落ちた。派生がポリシーを外したときに参照が切れないよう、手順書ではパスを書かず名前だけにした
- [x] テストの件数を確認し、記録する: 685 → 678（-7。D3 の5件、B2・B5 の2件）。`uv run pytest` 678 passed

## フェーズ4: 4段検証（ステップ6）

- [ ] 段1: 静的検証
  - [ ] `uv run pytest`
  - [ ] `uv run ruff check .`
  - [ ] `uv run basedpyright`
  - [ ] `python3 scripts/steering_lint.py`
- [ ] 段2: 実挙動検証（manifest をわざと壊して検出を確認、テストの差分が削除だけであることの確認、この WP の requirements.md への新しい区分の適用の観察）
  <!-- 観察できなかった項目があれば、この行の位置に「未確認: 項目(試した手段・理由)」を記録し、PR本文の「人の確認が必要な項目」に載せる -->
- [ ] 段3: コードレビューと指摘対応
- [ ] 段4: スペック準拠検証と文書レビュー（「文書レビュー」の受け入れ条件の判定を含む）と指摘対応

## フェーズ5: 振り返りとドキュメント更新（ステップ7）

- [ ] 永続ドキュメントの更新要否を判断し、必要な更新とレビューを完了
- [ ] README類の更新要否を判断し、必要なら更新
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
