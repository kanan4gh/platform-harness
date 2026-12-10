# タスクリスト

## 作業状態

- **状態**: active
- **状態更新日時**: 2026-12-10T20:47:28+09:00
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
| 実装フェーズ（フェーズ1〜4） | ステップ5 |
| 4段検証 | ステップ6 |
| 振り返りとドキュメント更新 | ステップ7 |
| `complete`遷移・最終品質ゲート・PR | ステップ7終端・ステップ8（手順管理） |

技術的理由でタスクが不要になった場合だけ、取り消し線と具体的理由を付けて完了扱いにする。時間や難易度を理由に使わない。

---

## フェーズ1: AGENTS.md と add-feature 手順（実装フェーズ / ステップ5）

- [x] AGENTS.md: 層の見出しと冒頭の段落を改め、記入欄2つと HTML コメントを削除する（決定1）
- [x] AGENTS.md: 「ハーネスの道具（固定）」に前提の1文を足し、「アプリのテストの置き場」を移す（決定1・5）
- [x] AGENTS.md: 補足（層の説明、新しいプロダクトを始めるとき、技術スタックを変更するとき、汎用層を更新したとき、チームで使うとき）と、手順書の列挙を直す（決定1）
- [x] add-feature 手順: 「プロダクトの道具の導入」の節を置き、ステップ4から参照する。段1とステップ8の「技術スタック固有層」を直す（決定3・4）

## フェーズ2: 手順書・文書・アダプタ（実装フェーズ / ステップ5）

- [x] `docs/procedures/tech-stack-switch.md` を削除する（決定2）
- [x] setup-project 手順と `.claude/commands/setup-project.md` のステップ7を直す（決定4）
- [x] `.claude/commands/add-feature.md`・`.agents/skills/add-feature/SKILL.md`・`.claude/README.md` の段1・ゲートの記述を直す（決定3）
- [x] derived-customization・derived-project-rollout・distill を直す（決定10）
- [x] harness-guide.md を直す（決定8）
- [x] `docs/architecture.md`（雛形）のコメントを直す（決定12）

## フェーズ3: スキル・設定のコメント・manifest（実装フェーズ / ステップ5）

- [x] 設計スキル10ファイルの注記の参照先を直す（決定7）
- [x] repository-structure のテンプレート65行を AGENTS.md の節を指す形にする（決定5）
- [x] development-guidelines のテンプレートに「プロダクトの確認コマンド」の枠を足す（決定3）
- [x] `.devcontainer/devcontainer.json`・`postCreate.sh`・`.mcp.json.example`・`pyproject.toml` のコメントを直す（決定12）
- [x] manifest: include_paths・required_paths から外し、AGENTS.md と harness-guide.md を harness ゾーンへ移す（決定9）

## フェーズ4: テスト（実装フェーズ / ステップ5）

- [x] `test_tech_stack_neutrality.py` を決定11のとおり直す
- [x] `test_derived_customization.py`・`test_derived_project_rollout.py`・`test_distill_procedure.py` を変更に合わせて更新する

## フェーズ5: 4段検証（ステップ6）

- [ ] 段1: 静的検証
  - [ ] `uv run pytest`
  - [ ] `uv run ruff check .`
  - [ ] `uv run basedpyright`
  - [ ] `python3 scripts/steering_lint.py` と `python3 scripts/metered_automation_lint.py`
- [ ] 段2: 実挙動検証
  - [ ] 参照の残りを grep で数える（S-AC4）
  - [ ] 配布物を一時ディレクトリに生成し、宣言との一致を観察して品質ゲートを流す。配布物の中で setup-project → harness-guide → add-feature の流れをたどる（S-AC5・S-AC6）
  - [ ] `git diff main -- tests/` で追加したテスト関数がないことを確かめる（S-AC8）
- [ ] 段3: コードレビューと指摘対応
- [ ] 段4: スペック準拠検証と指摘対応

## フェーズ6: 振り返りとドキュメント更新（ステップ7）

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

{リリースする / しない / 保留 と理由}
