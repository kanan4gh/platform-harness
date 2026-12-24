# タスクリスト

## 作業状態

- **状態**: active
- **状態更新日時**: 2026-12-25T05:17:57+09:00
- **使用ハーネス**: Claude Code

## 作業履歴

_記録なし_

## フェーズ1: 手順書と配布の変更（実装フェーズ / ステップ5）

- [x] A: `docs/procedures/add-feature.md` から G3 を外し、「ハーネスの設定を変える機能」を足す（決定1・2）
- [x] B: `docs/procedures/harness-acceptance.md` を正典専用にする（決定3・4）
  - [x] 計画と記録、ステップ8との接続（戻り方を含む）、リリースノートの決まり
  - [x] `distribution/template-manifest.json`、`docs/procedures/template-distribution.md`
- [x] C: `docs/procedures/derived-project-rollout.md`（決定5）
- [x] D: ほかの文書とひな形（決定6）
  - [x] `docs/procedures/` の `steering.md`、`templates/requirements.md`、`validate-implementation.md`、`product-tooling.md`、`derived-customization.md`、`distill.md`
  - [x] `AGENTS.md`、`docs/external-automation-policy.md`、`docs/harness-guide.md`、`.steering/example/requirements.md`、`.github/pull_request_template.md`
  - [x] `.claude/README.md`、`.claude/commands/add-feature.md`、`.codex/README.md`、`.agents/skills/add-feature/SKILL.md`、`.kiro/README.md`、`.kiro/skills/add-feature/SKILL.md`
- [x] テスト: `tests/procedures/test_approval_gates.py`、`tests/adapters/test_harness_acceptance.py`、`tests/distribution/test_template_manifest.py`（決定7）

## フェーズ2: 変えた後の照合（実装フェーズ / ステップ5）

- [x] 規則の対応表を分岐元の文と照らし、漏れを直す（S-AC2）
- [x] 前後の文字数を数える（S-AC11）

## フェーズ3: 4段検証（ステップ6）

- [ ] 段1: 静的検証
  - [ ] `uv run pytest`、`uv run ruff check .`、`uv run basedpyright`
  - [ ] `uv run pytest scripts/tests` と `uv run pytest distribution/tests`（S-AC7）
- [ ] 段2: 実挙動検証
  - [ ] リンクと節名の参照を、正典と配布物で調べる（S-AC4）
  - [ ] 独立した文脈のエージェントに5問を聞く（S-AC5）
  - [ ] 使い捨ての派生に同期 CLI で取り込む（S-AC6）
  - [ ] 順序と決まりを崩すと検査が落ちることを見る（S-AC3・S-AC9・S-AC10）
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
