# タスクリスト

## 作業状態

- **状態**: complete
- **状態更新日時**: 2026-12-09T06:59:38+09:00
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

- [x] 段1: 静的検証
  - [x] `uv run pytest`（678 passed）
  - [x] `uv run ruff check .`（docstring の行長 E501 を1件直して All checks passed）
  - [x] `uv run basedpyright`（0 errors）
  - [x] `python3 scripts/steering_lint.py`（違反なし）。あわせて `metered_automation_lint.py` も passed
- [x] 段2: 実挙動検証（manifest をわざと壊して検出を確認、テストの差分が削除だけであることの確認、この WP の requirements.md への新しい区分の適用の観察）
  - manifest の破壊1: `include_paths` から `docs/procedures/tech-stack-switch.md` を外す → `tests/distribution/test_template_distribution.py` の `test_real_manifest_*` 4件が `DistributionError: required_paths are not included: docs/procedures/tech-stack-switch.md` で失敗（検出）。`git checkout` で戻した
  - manifest の破壊2: `include_paths` に `tests/procedures/test_derived_customization.py` を入れる → 同じく `DistributionError: forbidden_paths are included: tests/procedures/test_derived_customization.py` で失敗（検出）。戻した後、作業ツリーがクリーンなことを確認
  - テストの差分（`git diff 717c27a -- tests/`）: 追加は2ファイルの docstring の2行ずつだけ（配布しない理由の説明を `forbidden_paths`・`required_paths` へ書き換え）。assert の追加はない
  - 新しい区分の適用: この WP の requirements.md の受け入れ条件は、手順書・アダプタの変更を「文書レビュー」、テストの削除・manifest を「自動テスト」「エージェントの実機操作」で書けた。契約テストの基準（5項目）に当たる条件はない（承認ゲート・外部書き込み・秘密情報・ガード・外部自動化ポリシーの規則そのものは変えていない）
  <!-- 観察できなかった項目があれば、この行の位置に「未確認: 項目(試した手段・理由)」を記録し、PR本文の「人の確認が必要な項目」に載せる -->
- [x] 段3: コードレビューと指摘対応（`Skill('code-review')`、7件）
  - 対応: (1) requirements.md の B の条件と G3 の条件が、基準3の対象文書でないのに「文書レビュー」だった → 確認方法を「エージェントの実機操作（`git diff`）」等へ直した（G3: `git diff 717c27a` でアダプタの frontmatter・`.claude/settings.json`・フック・agents に変更なしを確認） (2) Claude の写しが契約テストの基準5項目を再掲 → 段4の文書レビューの指摘2と同じく削った (3) `.claude/README.md` の段4の説明が「docsを変更した場合」のまま → 対象文書と文書レビューの判定に合わせた (4) validator と doc-reviewer の判定の優先が未定 → validate-implementation.md の観点1に「文書レビューだけの条件は段4の文書レビューの判定を正とし、異なれば相違点として報告」を足した
  - 対応しない: (5) テンプレートの確認方法と基準3の一覧が古い → F の範囲（スコープ外）。振り返りに記録 (6) D3 以外にも outfit パイロットのデータを見るテスト（`test_procedure_requires_local_and_interactive_validation_without_paid_automation` の `outfit_manifest` 利用、`test_platform_issue_does_not_modify_derived_project`）が残る → 上位の分類で D3 に入っていないため触らない。振り返りに記録 (7) Issue がこのリポジトリにない → 依頼の指示（Issue を作らない）どおり
- [x] 段4: スペック準拠検証と文書レビュー（「文書レビュー」の受け入れ条件の判定を含む）と指摘対応
  - implementation-validator: ✅ 準拠（受け入れ条件 10/10。記録済みの乖離1件: `outfit_manifest` を残した）
  - doc-reviewer: 総合 4.2/5。「文書レビュー」の条件5件はすべて ✅（B の条件は design.md を読まず判定不能 → 段3の対応で確認方法を変えた）
  - 対応: 指摘1（基準に当たる条件で文書レビューを併記してよいか）→ add-feature.md と Claude の写しに「自動テストに併記する場合に限って使える」を足した / 指摘2（写しが基準5項目を再掲）→ 削った / 指摘3（独立の強さの不一致）→ 区分の定義を「実行形態は段4の推奨に従う」にした / 指摘4（区分の誤りの検出・該当なしの扱い）→ review-docs.md に足した
  - 対応しない: 指摘5（ステップ7の docs 更新時のレビューが `docs/` のまま）→ ステップ7が更新するのは `docs/` の永続ドキュメントであり、今回の範囲（段4の対象）外。振り返りに記録 / 指摘6（テンプレート）→ F の範囲
  - 再検証（増分）: `uv run pytest` 678 passed

## フェーズ5: 振り返りとドキュメント更新（ステップ7）

- [x] 永続ドキュメントの更新要否を判断し、必要な更新とレビューを完了（不要: `docs/` 直下の永続ドキュメントに確認方法・段4のレビュー対象の記述はない（grep で確認）。手順書の変更は段4でレビュー済み）
- [x] README類の更新要否を判断し、必要なら更新（`.claude/README.md` は段3の指摘で更新済み・段4後の差分は増分テストで確認。ルートの `README.md` に該当の記述はない）
- [x] 実装後の振り返りを記録
- [x] 全テスト通過、lintエラーなし、リリース判断を記録（`uv run pytest` 678 passed、ruff・basedpyright・steering lint 通過。最終ゲートはステップ8）

> 上の全チェック完了後、`python3 scripts/steering_state.py finish --harness "Claude Code"`で`complete`へ遷移する。その後、add-featureステップ8で最終品質ゲートを1回実行する。ゲート失敗時は`resume`で`active`へ戻し、修正・再検証・振り返り更新・`complete`遷移をやり直す。

---

## 実装後の振り返り

### 実装完了日

2026-12-09

### 計画と実績の差分

**計画と異なった点**:

- 補助関数 `outfit_manifest` は、残すテスト（有料自動化の検査）が使っていたため削除しなかった。計画時に、削除する5件以外からの参照を確かめていなかった
- 手順書に足した外部自動化ポリシーへのパスの参照が、外してよい配布物の表の参照元の検査（既存の A 区分のテスト）で落ちた。派生がポリシーを外したときに参照が切れないよう、パスを書かず名前だけにした
- 段3の指摘で、`.claude/README.md`（段4の説明の写し）も変更対象に加えた。計画時の写しの探索が `add-feature` の名前のファイルに限られていた
- 段3の指摘で、この WP 自身の受け入れ条件のうち2件（B の扱い、G3 の判定）の確認方法を「文書レビュー」から「エージェントの実機操作」へ直した。対象がテストコード・ステアリングで、新しい規則の「基準3の対象文書」に当たらないため。新しい規則を作った WP で、その規則の適用範囲を最初に誤った
- テストの件数: 685 → 678（-7。D3 の5件、B2・B5 の2件）

**新たに必要になったタスク**:

- 段4の文書レビューの指摘で、基準に当たる条件に文書レビューを併記してよいか（「自動テストに併記する場合に限る」）、区分の誤りの扱い（review-docs で「区分の誤り」として指摘）を足した
- 段3の指摘で、implementation-validator と doc-reviewer の判定が食い違った場合の優先（文書レビューを正とし、相違点として報告）を validate-implementation.md に足した

**技術的理由でスキップしたタスク**:

- 該当なし

### 学んだこと

**技術的な学び**:

- 「配布される／このテストは配布されない」という検査は、manifest の `required_paths`・`forbidden_paths` の宣言に移すと、ビルダーの `load_manifest` が拒否し、既存の `test_real_manifest_*` が検出する。わざと壊して確かめると、4件のテストが `DistributionError` で落ちた
- 汎用のパス実在の検査は、手順書・アダプタのコードスパン 520 件のうち 33 件（約6%）が、例示・派生のパス・任意のファイル・実行時に作られるディレクトリで、正当に実在しない。除外の一覧の手作業の維持が必要になるため作らなかった

**プロセス上の改善点**:

- 写しを直す WP では、名前の一致するファイルだけでなく、規則の語（例: 「docsを変更した場合」）で全文を検索してから計画する
- 補助関数を消す計画では、残すテストからの参照を計画時に確かめる
- 「文書レビュー」は、対象が基準3の対象文書のときだけ使える。ステアリング・テストコードの確認は、git diff などの実機操作か、段4の implementation-validator に任せる（いまの区分にはステアリングの記録を確かめる区分がない）

### 次回への改善提案

- （F）テンプレート `docs/procedures/templates/requirements.md` の確認方法の一覧（3つ）と、パス判定の基準3の対象文書の一覧（スキルなし）が、手順書と食い違っている。F で直す
- （I・J）D3 に分類されなかったが outfit パイロットのデータを見るテストが残る（`test_procedure_requires_local_and_interactive_validation_without_paid_automation` の `outfit_manifest` 利用、`test_platform_issue_does_not_modify_derived_project`）。上位の分類の見直しの候補
- add-feature ステップ7の「ステップ7で `docs/` を更新した場合のレビュー」は `docs/` のままで、段4の対象（基準3の対象文書）と範囲が違う。ステップ7で対象文書を更新する場合を扱うかを、別の WP で決める
- 基準3の対象文書に、サブエージェントの定義（`.claude/agents/`・`.codex/agents/`・`.kiro/agents/`）が明示されていない
- 確認方法の区分に、ステアリングの記録（G3 の判定など）を確かめる区分がない。現状は段4の implementation-validator の観点1が担う
- steering_state.py の `--steering` はサブコマンドより前に置く必要がある（手順書の例と違う。WP-D からの申し送り。この WP では直さない）

### リリース判断

| 観点 | 評価 |
|---|---|
| ユーザー価値のあるまとまりか | Yes（文書だけの変更をレビューで確かめる規則と、文言固定テストを増やさない規則が入る） |
| 未解決の重大バグ | なし |
| 適切なバージョン種別 | リリース不要（波0の WP をまとめて v1.10.0 にする指示） |

**提案**:

この WP 単独ではリリースしない。波0（A1・A2・B・D・H）をまとめて v1.10.0（MINOR: 手順の規則の追加）としてリリースする。
