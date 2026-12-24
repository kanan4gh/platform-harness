# タスクリスト

## 作業状態

- **状態**: active
- **状態更新日時**: 2026-12-24T14:01:53+09:00
- **使用ハーネス**: Claude Code

## 作業履歴

_記録なし_

## フェーズ1: テストの移動と整理（実装フェーズ / ステップ5）

- [x] 残すテストを `tests/lint/test_tool_contracts.py` と `tests/distribution/test_template_manifest.py` へまとめる
- [x] 8ファイルを `scripts/tests/` へ移す（関数の本体は変えない）
- [x] `distribution/template-manifest.json` と `scripts/metered_automation_policy.json` のパスを直す（移動と同じコミット）
- [x] C の6件を整理する（残す1、捨てる2、まとめる3）
- [x] 前後の収集結果と関数の本体を機械的に照合する（S-AC1〜3）

## フェーズ2: 動かす条件と参照（実装フェーズ / ステップ5）

- [x] `scripts/tests/README.md` を書き、`include_paths` に足す
- [x] `AGENTS.md`（1行の追加、テストの置き場の一覧）と `.claude/README.md` を直す
- [x] `derived-project-rollout.md`（フェーズ4、移行の節）、`template-distribution.md`（原則、配布物の検証コピーでの実行）、同期のテストの docstring を直す
- [x] `external-automation-policy.md` と `tests/lint/test_worktree_scan_exclusion.py` のパスを直す
- [x] 配布物のコピーで対象を1つずつ外して確かめ、`derived-customization.md` の一覧を直す
- [x] 旧パスの残りを `git grep` で探して直す

## フェーズ3: 4段検証（ステップ6）

- [x] 段1: 静的検証
  - [x] `uv run pytest`、`uv run pytest scripts/tests`、`uv run pytest distribution/tests`（並行して動かす）
  - [x] `uv run ruff check .`、`uv run basedpyright`
  - [x] steering lint、有料自動化 lint、ハーネスゾーンの同一性の検査
- [x] 段2: 実挙動検証
  - [x] 規則を崩す確認（S-AC5）を `mutation.txt` に残す
  - [x] 前後の配布物の差、コピーでのゲートと外したテスト（S-AC6）
  - [x] 使い捨ての派生への同期（S-AC7）
  - [x] pytest の時間と文字数の前後（S-AC8、S-AC9）
- [ ] 段3: コードレビューと指摘対応
- [ ] 段4: スペック準拠検証・文書レビューと指摘対応

## フェーズ4: 振り返りとドキュメント更新（ステップ7）

- [ ] 永続ドキュメントの更新要否を判断し、必要な更新とレビューを完了
- [ ] README類の更新要否を判断し、必要なら更新
- [ ] 実装後の振り返りを記録
- [ ] 全テスト通過、lintエラーなし、リリース判断を記録

## 見つけた不備（今回は直さない）

- `distribution/` は型検査と有料自動化 lint の対象に入っていないため、既存の `distribution/tests/test_sync_derived_project.py` はどちらでも検査されない

## 計画からの差（実装中の記録）

- 毎回のゲートの件数は、見込みの241件ではなく243件になる。`test_aws_does_not_appear_in_distributed_files` が配布するファイルごとに1件あり、`scripts/tests/README.md` と `tests/lint/test_tool_contracts.py` の2件が増えたため
- 規則を崩す確認で、テンプレートの「作業履歴」の見出しを変えてもテストは落ちなかった。変更前のテストでも同じ（状態遷移の道具が節を補う）なので、検査が狭くなったものではなく、直さない

## 段2の結果

- 外したテスト: `scripts/tests` 289件、`distribution/tests` 53件がすべて成功
- 規則を崩す確認: 23例のうち22例で、期待したテストが落ちた。残る1例は上のとおり
- 配布物: 変更後のコピーでゲートの6項目と、外したテスト256件が成功。前後の差は計画したファイルだけ
- 同期: 使い捨ての派生で、置換9・追加9・削除7・出所1・裁定0。取り込み後のゲートと外したテストが成功
- pytest の時間（続けて1回ずつ。変更前 → 変更後）: 正典 28.0秒 → 1.7秒、配布物 26.3秒 → 1.8秒
- 毎回読む文書の文字数: AGENTS.md 8,557 → 8,660（道具のテストを動かす条件への参照を1行足したため）、add-feature.md 16,110 と steering.md 7,191 は変更なし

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
