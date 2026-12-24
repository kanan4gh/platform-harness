# タスクリスト

## 作業状態

- **状態**: active
- **状態更新日時**: 2026-12-24T08:55:00+09:00
- **使用ハーネス**: Claude Code

## 作業履歴

_記録なし_

## フェーズ1: 規則ごとにまとめる（実装フェーズ / ステップ5）

- [x] 上位の確認結果を design.md に反映し、照合する
- [x] `tests/procedures/test_approval_gates.py` を作り、M3〜M6 と setup-project の Claude アダプタの検査を置く
- [x] `test_add_feature_ordering.py` を M1・M2 と残す5件に縮める
- [x] `test_derived_customization.py` を M7〜M9 と残す2件に縮める
- [x] `test_tech_stack_neutrality.py` を M10 と残す2件に縮め、`AWS_TERMS` に環境変数名を足す
- [x] `test_skill_norm_alignment.py` を M11・M12 に縮める
- [x] `test_harness_acceptance.py` と `test_kiro_adapter.py` を M13〜M15 と残す4件に縮める

## フェーズ2: ファイルと参照の整理（実装フェーズ / ステップ5）

- [x] まとめ終えた4ファイルを消す（`test_derived_project_rollout.py`・`test_distill_procedure.py`・`test_setup_project_procedure.py`・`test_template_distribution_procedure.py`）
- [x] `distribution/template-manifest.json` の `forbidden_paths` と、`tests/distribution/test_template_distribution.py` の名前の確認を直す
- [x] 使わなくなった関数・定数・import がないことと、対応表との一致を確かめる

## フェーズ3: 4段検証（ステップ6）

- [ ] 段1: 静的検証
  - [ ] `uv run pytest`
  - [ ] `uv run ruff check .`
  - [ ] `uv run basedpyright`
- [ ] 段2: 実挙動検証
  - [ ] 複製で、まとまりごとに規則を崩して落ちることを確かめる（S-AC2）
  - [ ] 複製で3か所以上を言い換えて通ることを確かめる（S-AC3）
  - [ ] 変更の前後の配布物を比べる（S-AC5）
  - [ ] 分量と pytest の時間の前後を測る（S-AC4・S-AC7）
- [ ] 段3: コードレビューと指摘対応
- [ ] 段4: スペック準拠検証と指摘対応

## フェーズ4: 振り返りとドキュメント更新（ステップ7）

- [ ] 永続ドキュメントの更新要否を判断し、必要な更新とレビューを完了
- [ ] README類の更新要否を判断し、必要なら更新
- [ ] 実装後の振り返りを記録
- [ ] 全テスト通過、lintエラーなし、リリース判断を記録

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
