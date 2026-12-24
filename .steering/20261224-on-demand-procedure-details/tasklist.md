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
- [x] D: 契約テストの基準を縮める（決定4）
- [x] E: 「規律の担保」を縮める（決定5）
  - [x] `steering.md`、`template-distribution.md`
  - [x] `scripts/steering_lint.py`、`scripts/local_quality_gate.py` の docstring
- [x] F: `AGENTS.md` の「補足」を外す（決定6）
  - [x] `AGENTS.md`、`docs/harness-guide.md`
  - [x] `distribution/template-manifest.json` の変換、`derived-project-rollout.md` の見出しの記述

## フェーズ2: 移した後の照合（実装フェーズ / ステップ5）

- [x] 規則の対応表を分岐元の文と照らし、漏れを直す（S-AC2）
- [x] 前後の文字数を数える（S-AC1）

## フェーズ3: 4段検証（ステップ6）

- [x] 段1: 静的検証
  - [x] `uv run pytest`
  - [x] `uv run ruff check .`
  - [x] `uv run basedpyright`
  - [x] `uv run pytest scripts/tests` と `uv run pytest distribution/tests`（S-AC5）
- [x] 段2: 実挙動検証
  - [x] 独立した文脈のエージェントに3つの問いを聞く（S-AC3）
    - 承認時に足された2問（依存を1つ足すだけの機能、フックを変える機能）も含む。全問正しい答えだった。記録は `/private/tmp/harness-reports/wp-q4/walkthrough.md`
  - [x] リンクと節名の参照を調べる（S-AC4）
    - 相対リンク57件を調べた。切れたものはない（検出した5件は PRD テンプレートの記入欄で、分岐元と同じ）
  - [x] 使い捨ての派生に同期 CLI で取り込む（S-AC6）
    - v1.14.0 と分岐元の配布物から、どちらも裁定0で取り込み、結果は新しい配布物と一致し、ゲートも通った
  - [x] 8-B の順序を崩すと検査が落ちることを見る（S-AC8）
    - 順序の入れ替えと、8-B の案内の削除の両方で落ちた
- [x] 段3: コードレビューと指摘対応
  - 採用1件: `steering.md` の「失敗したら 8-A の手順2に従って戻る」が、8-B の G3 の後の最終ゲートにも当たり、G3 をやり直さずに進めると読めた。変更前に 8-A の手順2が当たっていた範囲（候補ゲートと 8-A の最終ゲート）に限った
- [x] 段4: スペック準拠検証と指摘対応
  - 準拠検証: 乖離なし。採用2件: 段1・段2の記録が実態より遅れていた（直した）。対応表 E に「終了コード2」と「変更のない履歴」の行き先を補った
  - 文書レビュー: S-AC2・S-AC4・S-AC8 は合格。対応表にない規則の消失はない。採用3件: 失敗時の戻り方が setup-project などにも当たる（段3の修正に含めた）、道具の導入を読む条件に「アプリのコードのディレクトリを足す、移す」がない、更新してよいテストの限定「文書の変更で」が落ちていた
  - 見送り2件: `AGENTS.md` に `UPDATED` の更新を促すコメントを足す案（決定6の範囲を広げる。実害は小さい）、v1.11.0 への移行の探す語に「補足」の見出しを足す案（版ごとの移行の整理は範囲外）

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
