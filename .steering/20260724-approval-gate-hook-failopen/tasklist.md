# タスクリスト

## フェーズ1: 共有ロジック(steering_lint)

- [x] `scripts/steering_lint.py` に `COMPLETED_PATTERN` と `has_completed_tasks(text)` を追加
- [x] `tests/lint/test_steering_lint.py` に `has_completed_tasks` の検証を追加(`[x]`/`[X]`/スキップ表記/完了ゼロ)

## フェーズ2: Claude hook

- [x] `.claude/hooks/check_tasklist_complete.py` に未着手フェイルオープンのガードを追加(import更新・content1回読み)
- [x] `tests/hooks/test_check_tasklist_complete.py`: 未着手→None テストを追加、既存の未着手block想定テストを着手済みに更新

## フェーズ3: Codex hook

- [x] `.codex/hooks/check_tasklist_complete.py` にガードを追加(状態ファイルロジックの前に配置)
- [x] `tests/hooks/test_check_tasklist_complete_codex.py`: 未着手→None テストを追加、連続ブロックガード系テストを着手済みtasklistに更新

## フェーズ4: Kiro hook

- [x] `.kiro/hooks/check_tasklist_complete.py` にガードを追加(状態ファイルロジックの前に配置)
- [x] `tests/hooks/test_check_tasklist_complete_kiro.py`: 未着手→None テストを追加、連続ブロックガード系テストを着手済みtasklistに更新

## フェーズ5: 手順書・README同期

- [x] `docs/procedures/add-feature.md` ステップ4.5付近に承認ゲートのfail-open挙動を明記
- [x] `.claude/README.md` / `.kiro/README.md` のStopフック契約記述を未着手fail-open対応に正確化

## フェーズ6: 検証(4段)

- [x] 段2: 3ハーネスhookを実データ(未着手/着手済みtasklist)で実行し挙動を観察(未着手→fail-open・Codex状態ファイル未作成・着手済み→block を確認)
- [x] 段3: 変更差分のセルフレビュー(3hookのガード配置一貫性・テスト意図保持の確認)
- [x] 段4: スペック準拠検証(受け入れ条件7項目を実装と突合。ハーネス方針によりサブエージェントを起動せずインラインで実施)
- [x] 最終品質ゲートを全体で1回パス(実行後に確認)
  - [x] `uv run python3 scripts/local_quality_gate.py`

---

## 実装後の振り返り

### 実装完了日
2026-07-24

### 計画と実績の差分

**計画と異なった点**:
- 計画では変更対象を「3 hook＋steering_lint＋add-feature.md」としていたが、`.claude/README.md`・`.kiro/README.md` のStopフック契約記述も「未完了があればblock」と述べており、契約変更に合わせて正確化した(フェーズ5に追加)

**新たに必要になったタスク**:
- README 2件のStopフック契約記述の正確化(実装との整合のため)

**技術的理由でスキップしたタスク**（該当する場合のみ）:
- なし

### 学んだこと

**技術的な学び**:
- Codex/Kiro hook では未着手ガードを状態ファイルロジックの**前**に置くことで、承認ゲートで状態ファイル(`stop_guard.json`)を生成しないことを実挙動で確認した。ガードの配置順序が副作用(状態ファイル作成)の有無を左右する
- 契約変更は3 hook のテストに波及し、特にCodex/Kiroの「連続ブロックガード」系テストは未着手tasklistでブロックを起こす前提だったため、着手済み(`- [x] done` 付き)tasklistへ置換しないとガード自体を検査できなくなる。テストが暗黙に旧契約へ依存していた

**プロセス上の改善点**:
- 前PR #27 で明文化した「品質ゲート2回実行」運用を本作業でも踏襲した
- 段4のスペック準拠検証を、ハーネスの「サブエージェントを勝手に起動しない」方針に合わせてインライン実施した。受け入れ条件を1項目ずつ実装・テスト・実挙動と突き合わせる形で代替した

### 次回への改善提案
- distill 候補5・6(Playwrightダイアログ・worktreeパス確認)はドキュメント追加で独立。本PRマージ後に環流する(候補5はplatform-harnessにverifyスキル/ドキュメントが無いため置き場所の決定が必要)

### リリース判断

**前提条件の確認**:
- [x] 全テスト通過(157件、ローカル品質ゲート全5チェック通過)
- [x] リントエラーなし(ruff / basedpyright)
- [x] リリースノートに記載すべき変更内容が整理されている(PR本文で候補3の修正を説明)

**評価**:

| 観点 | 評価 |
|---|---|
| 今回の変更はユーザーにとって価値のあるまとまりか | Yes(承認ゲートでのStopフック割り込みを3ハーネス共通で解消) |
| 未解決の重大バグはないか | なし |
| 適切なバージョン種別 | リリース不要(platform-harnessはアプリ配布物を持たない。PRマージで各派生プロジェクトが同期) |

**提案**:
PRを作成し、マージはユーザーの判断に委ねる。
