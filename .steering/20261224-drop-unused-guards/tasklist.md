# タスクリスト

## 作業状態

- **状態**: active
- **状態更新日時**: 2026-12-24T16:12:00+09:00
- **使用ハーネス**: Claude Code

## 作業履歴

_記録なし_

## フェーズ1: A 有料自動化の検査を捨てる（実装フェーズ / ステップ5）

- [x] 検査を消す: `scripts/metered_automation_lint.py`、`scripts/metered_automation_policy.json`、`scripts/tests/test_metered_automation_lint.py`、`distribution/template-manifest.json` の3行
- [x] ゲートを5項目にする: `scripts/local_quality_gate.py`、`scripts/tests/test_local_quality_gate.py`（`[6/6]`）
- [x] 毎回のテストを直す: `tests/lint/test_tool_contracts.py`（1関数と import）、`tests/procedures/test_derived_customization.py`（POLICY と1関数）、`tests/lint/test_worktree_scan_exclusion.py` の例
- [x] 方針を直す: `docs/external-automation-policy.md`（2節を消し、手順4を直す）
- [x] 参照を直す: `AGENTS.md`、`docs/procedures/steering.md`（項目数）、`docs/procedures/harness-acceptance.md` の自動検証の表、`scripts/tests/README.md`、`.claude/skills/development-guidelines/guides/process.md`（要れば）
- [x] `docs/procedures/derived-customization.md` を直す: 「落ちる検査」の列を実測に合わせる、直し方の段落、記録の例、README の扱い、コマンド例の説明
- [x] `docs/procedures/derived-project-rollout.md` を直す: 移行の節（設定とゲートの項目）、旧い項目の削除、フェーズ4の2
- [x] A をローカルコミット（`Refs #93`）

## フェーズ2: B 重なり検査を捨てる（実装フェーズ / ステップ5）

- [x] `scripts/check_pr_file_overlap.py`、`scripts/tests/test_check_pr_file_overlap.py`、配布の一覧の2行を消す
- [x] `docs/procedures/distill.md` の7とレポート様式を縮め、移行の節の導入文に重なり検査を足す
- [x] B をローカルコミット（`Refs #93`）

## フェーズ3: C 更新を促すフックを捨てる（実装フェーズ / ステップ5）

- [x] `.claude/settings.json` から `hooks` の登録を外す（ほかは変えない）
- [x] フックの実装とテストを消し、`.claude/hooks/.gitkeep` を足し、配布の一覧を直す
- [x] Python 3.9 の構文検査を `scripts/tests/test_steering_lint.py` へ移し、`scripts/steering_lint.py` のコメントを直す
- [x] 毎回のテストを直す: `tests/adapters/test_stop_hook_absence.py`、`tests/lint/test_type_check_scope.py`、`tests/lint/test_tool_output_ignored.py`、`tests/lint/test_worktree_scan_exclusion.py`
- [x] 説明を直す: `.claude/README.md`、`CLAUDE.md`、`AGENTS.md`、`.claude/skills/steering/SKILL.md`、`.agents/skills/add-feature/SKILL.md`、`.codex/README.md`、`.kiro/README.md`、`docs/procedures/harness-acceptance.md`（Claude Code の7）、`docs/procedures/add-feature.md`（例だけ）、`scripts/tests/README.md`
- [x] `docs/procedures/derived-project-rollout.md` の移行の節に、フックと `.claude/settings.json` の項目を足す
- [x] C をローカルコミット（`Refs #93`）

## フェーズ4: D 派生の同期のレビュー範囲（実装フェーズ / ステップ5）

- [x] `docs/procedures/derived-project-rollout.md` フェーズ4の3と、`docs/procedures/add-feature.md` ステップ6の1文
- [x] D をローカルコミット（`Refs #93`）

## フェーズ5: 4段検証（ステップ6）

- [x] 段1: 静的検証
  - [x] `uv run pytest`、`uv run ruff check .`、`uv run basedpyright`、3つの lint
  - [x] `uv run pytest scripts/tests`、`uv run pytest distribution/tests`（後者は1回だけ）
- [x] 段2: 実挙動検証
  - [x] 規則を崩した確認（S-AC2）と、参照の検索（S-AC1）、設定の差分（S-AC3）
  - [x] 配布物のコピーでの確認（S-AC4）と、対象を1つずつ外した実測（S-AC12）
  - [x] 使い捨ての派生への同期（S-AC5）と、文字数・件数・時間の計測（S-AC9）
  - 未確認: なし。`/hooks` の表示と、編集時にフックのエラーが出ないことは、G3 で人が確認する
- [x] 段3: コードレビューと指摘対応
  - 採用2件: G3 の手順7が、自前のフックを持つ派生を不合格にする／派生がフックを足すときの 3.9 の注意が消えていた
- [ ] 段4: スペック準拠検証・文書レビューと指摘対応

## フェーズ6: 振り返りとドキュメント更新（ステップ7）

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
