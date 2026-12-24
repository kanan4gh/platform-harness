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
  - `docs/procedures/` の合計は 83,603 → 83,114（−489）。毎回読む量は Claude Code が 32,574 → 31,636、Codex が 32,989 → 31,908

## フェーズ3: 4段検証（ステップ6）

- [x] 段1: 静的検証
  - [x] `uv run pytest`、`uv run ruff check .`、`uv run basedpyright`
  - [x] `uv run pytest scripts/tests` と `uv run pytest distribution/tests`（S-AC7）
    - 236件・177件・53件が成功。後の2つは分割して同時に動かした
- [x] 段2: 実挙動検証
  - [x] リンクと節名の参照を、正典と配布物で調べる（S-AC4）
    - 新しく切れたものは、正典でも配布物でも0件
  - [x] 独立した文脈のエージェントに5問を聞く（S-AC5）
    - 全問正しい答えだった。記録は `/private/tmp/harness-reports/wp-q5/walkthrough.md`
  - [x] 使い捨ての派生に同期 CLI で取り込む（S-AC6）
    - 未変更の派生は裁定0。結果は配布物と一致し、ゲートは終了コード0
  - [x] 順序と決まりを崩すと検査が落ちることを見る（S-AC3・S-AC9・S-AC10）
    - 6通りに崩し、すべて検査が落ちた
- [x] 段3: コードレビューと指摘対応
  - 採用3件（どれもアダプタの文）: Claude Code の照合する場所に `permissionMode`・フック・MCP の指定がなかった。Codex に、変えた設定に近い操作を見る案内がなかった。Kiro IDE には `allowedTools` がなく、Supervised モードでないと編集が承認なしで通る（公式文書で確かめた）
- [x] 段4: スペック準拠検証と指摘対応
  - 準拠検証: 乖離なし
  - 文書レビュー: S-AC1 は合格。S-AC2 と S-AC9 は、次の採用3件を直して満たした。MCP の「有効化」が「人の確認」の対象から抜けていた。展開完了記録の「配布物と同一」が事実と合わない場合があった。受け入れ記録へのリンクと、作成済みの PR へ push する決まりが、対応表にないまま消えていたので `harness-acceptance.md` に戻した（消えた規則は残っていない）
  - 承認された文案と異なる所は、段3・段4の採用6件だけである。どれも抜けた範囲と規則を戻す修正で、承認ゲートと契約テストの基準は変えていない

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
