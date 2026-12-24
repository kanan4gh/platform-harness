# タスクリスト

## 作業状態

- **状態**: complete
- **状態更新日時**: 2026-12-24T16:23:24+09:00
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
- [x] 段4: スペック準拠検証・文書レビューと指摘対応
  - 採用6件: 参照の数（3か所→2か所。分岐元からの誤り）、方針の文書から禁止の明記が消えていた、フェーズ4の文の読み違い、`CLAUDE.md` の書き方、`.kiro/README.md` の差分でなくなった行、証跡の置き場
  - 見送り1件: `docs/procedures/steering.md` の「非強制の通知は併用してよい」。特定のフックを指さない一般の決まりで、残すと計画で決めたため
  - 文書レビューの判定: S-AC1・S-AC10・S-AC11 はすべて合格

## フェーズ6: 振り返りとドキュメント更新（ステップ7）

- [x] 永続ドキュメントの更新要否を判断し、必要な更新とレビューを完了（実装で直した文書のほかに更新は要らない）
- [x] README類の更新要否を判断し、必要なら更新（ルートの `README.md` は消した道具に触れておらず、不要）
- [x] 実装後の振り返りを記録
- [x] 全テスト通過、lintエラーなし、リリース判断を記録

---

## 実装後の振り返り

### 実装完了日

2026-12-24

### 計画と実績の差分

**計画と異なった点**:

- 段4の指摘で、`docs/external-automation-policy.md` の「目的」に禁止の1文を足した。禁止の明記が、消した節にだけあったため
- `docs/procedures/harness-acceptance.md` の手順7は「フックがないこと」でなく「`settings.json` の登録と一致すること」とした。派生が自前のフックを持てるため
- `derived-customization.md` の参照の数は、計画の3か所でなく2か所だった。分岐元からの誤りで、実物を数えて直した

**新たに必要になったタスク**:

- レビューの指摘への対応だけ。計画にないファイルの変更はない

**技術的理由でスキップしたタスク**:

- 該当なし

### 学んだこと

**技術的な学び**:

- フォルダーの中身をすべて消すと、そのフォルダーを指す設定（ここでは型検査の対象）が壊れる。消す前に、フォルダーを名指しする設定を探す
- 混在ゾーンの `pyproject.toml` を変えると、同期 CLI は何も変えていない派生でも `.python-version` と `uv.lock` を裁定に出す。正典の1行の変更が、すべての派生の手作業になる

**プロセス上の改善点**:

- 検査を捨てて方針を残すときは、方針の文が検査の説明の中にしか書かれていないことがある。消す節にだけある決まりを、消す前に拾う
- 計画の前に使い捨ての複製で2案を試したことで、承認の前に裁定の数を示せた
- 道具のテストはファイルごとに並列に動かすと、39秒が約10秒になった

### 次回への改善提案

- `pyproject.toml` をほかの理由で変える版で、フック用の設定とコメント、`.claude/hooks/.gitkeep` を一緒に片付ける
- `steering_state.py` と `harness_checksum_lint.py` には 3.9 の構文検査がない。要るかを別に判断する

### リリース判断

| 観点 | 評価 |
|---|---|
| ユーザー価値のあるまとまりか | Yes（派生の保守と同期のレビューが軽くなる） |
| 未解決の重大バグ | なし |
| 適切なバージョン種別 | MINOR（配布物から道具を外し、旧版からの移行の説明がある） |

**提案**:

整理の残り（Q4）と合わせるかを含め、時期は石原さんが決める。
