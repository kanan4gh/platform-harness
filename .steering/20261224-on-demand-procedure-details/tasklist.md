# タスクリスト

## 作業状態

- **状態**: active
- **状態更新日時**: 2026-12-24T16:48:47+09:00
- **使用ハーネス**: Claude Code

## 作業履歴

_記録なし_

## フェーズ1: 文書の移動（実装フェーズ / ステップ5）

- [x] C: G3 の要否の基準を `harness-acceptance.md` へ移す（決定3）
  - [x] `add-feature.md` ステップ4の2、`harness-acceptance.md`「G3の要否の基準」
  - [x] 正の場所を指す3文書（`steering.md`、`derived-project-rollout.md`、`derived-customization.md`）
- [x] A: 8-B の順序を1か所にする（決定1）
  - [x] `add-feature.md` ステップ8、`harness-acceptance.md`「add-feature ステップ8-Bとの接続」
  - [x] `tests/procedures/test_approval_gates.py` の対象
- [x] B: `docs/procedures/product-tooling.md` を作る（決定2）
  - [x] `add-feature.md` の案内とステップ4の1、`distribution/template-manifest.json`
  - [x] `.claude/README.md`、`derived-customization.md` の参照先
- [ ] D: 契約テストの基準を縮める（決定4）
- [ ] E: 「規律の担保」を縮める（決定5）
  - [ ] `steering.md`、`template-distribution.md`
  - [ ] `scripts/steering_lint.py`、`scripts/local_quality_gate.py` の docstring
- [ ] F: `AGENTS.md` の「補足」を外す（決定6）
  - [ ] `AGENTS.md`、`docs/harness-guide.md`
  - [ ] `distribution/template-manifest.json` の変換、`derived-project-rollout.md` の見出しの記述

## フェーズ2: 移した後の照合（実装フェーズ / ステップ5）

- [ ] 規則の対応表を分岐元の文と照らし、漏れを直す（S-AC2）
- [ ] 前後の文字数を数える（S-AC1）

## フェーズ3: 4段検証（ステップ6）

- [ ] 段1: 静的検証
  - [ ] `uv run pytest`
  - [ ] `uv run ruff check .`
  - [ ] `uv run basedpyright`
  - [ ] `uv run pytest scripts/tests` と `uv run pytest distribution/tests`（S-AC5）
- [ ] 段2: 実挙動検証
  - [ ] 独立した文脈のエージェントに3つの問いを聞く（S-AC3）
  - [ ] リンクと節名の参照を調べる（S-AC4）
  - [ ] 使い捨ての派生に同期 CLI で取り込む（S-AC6）
  - [ ] 8-B の順序を崩すと検査が落ちることを見る（S-AC8）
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
