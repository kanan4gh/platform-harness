# タスクリスト

## フェーズ1: 機構層(steering_lint)

- [x] `scripts/steering_lint.py` に軽量パス判定を追加
  - [x] `LIGHTWEIGHT_PATTERN`(行末アンカー・太字装飾・全角半角コロン許容)を定義
  - [x] `has_lightweight_declaration(steering_dir)` を追加
  - [x] `check_required_files` を宣言時 design.md 省略許可へ変更
  - [x] モジュール冒頭のドキュメント文字列に軽量パス省略の注記を追加
  - [x] outfit固有差分(`PLACEHOLDER_PATTERN`変更・`LEGACY_WITHOUT_ISSUE_URL`)は移植しないことを確認

## フェーズ2: テスト

- [x] `tests/lint/test_steering_lint.py` に軽量パステストを追加
  - [x] 宣言あり+design欠落=違反なし / 宣言あり+design存在=違反なし
  - [x] 宣言なし+design欠落=C1
  - [x] 「非適用」「適用外」=C1(誤許容しない)
  - [x] 後続テキスト付き宣言=C1(行末アンカー)
  - [x] requirements自体の欠落+design欠落=C1×2

## フェーズ3: 手順書・テンプレート

- [x] `docs/procedures/add-feature.md` にパス判定4基準・エスカレーション・増分検証・段3/段4並列・完了条件を追加
- [x] `docs/procedures/steering.md` モード1に軽量パス2ファイル構成を追記
- [x] `docs/procedures/templates/requirements.md` に軽量パス宣言欄+判定チェックリストを追加

## フェーズ4: 同期

- [x] `.claude/commands/add-feature.md` を手順書と同期
- [x] `AGENTS.md` 併用規約の「3ファイル」を通常パス3ファイル・軽量パス2ファイルへ更新

## フェーズ5: 品質チェック

- [x] ローカル品質ゲートを全体で1回パス(実行後に確認)
  - [x] `uv run python3 scripts/local_quality_gate.py`

---

## 実装後の振り返り

### 実装完了日
2026-07-24

### 計画と実績の差分

**計画と異なった点**:
- 移植は差分の単純コピーではなく、outfit-studio側の実装から軽量パス関連のみを選別して移植した。outfit固有の `PLACEHOLDER_PATTERN` 変更(CSS/JSONの波括弧対策)と `LEGACY_WITHOUT_ISSUE_URL`(outfit固有ディレクトリ名の grandfather)は環流対象外として除外した(計画どおり)

**新たに必要になったタスク**:
- なし(計画のフェーズ構成で完遂)

**技術的理由でスキップしたタスク**（該当する場合のみ）:
- なし

### 学んだこと

**技術的な学び**:
- 環流時は移植元の差分に無関係な改善や派生プロジェクト固有値が混在しうるため、diff全体をコピーせず環流基準(中立性)で選別する必要がある。`LEGACY_WITHOUT_ISSUE_URL` のような固有ディレクトリ名の直書きは正典に持ち込むと汚染になる
- `LIGHTWEIGHT_PATTERN` の行末アンカー(`$` + `re.MULTILINE`)により「非適用」「適用外」や後続テキスト付き宣言を誤許容しない設計が、テンプレートの「宣言行は行を完結させる」規約と対で成立する

**プロセス上の改善点**:
- ローカル品質ゲートの steering lint(C3)が、tasklist自身の「品質ゲート実行(実行後に確認)」タスクと振り返りのリリース判断チェックを未完了と判定するため、ゲートは2回実行が前提になる(1回目でゲート本体をパス→タスク完了マーク+振り返り記入→2回目で緑)。これは distill 2026-07-17 候補2で記録済みの既知事象であり、本作業でも再現した

### 次回への改善提案
- distill 候補2〜6は本PRがmainにマージされた後のmainを基準に再計画する(候補2は `scripts/steering_lint.py`、候補3は `.claude/hooks/check_tasklist_complete.py` と本作業の変更ファイルが重複するため)

### リリース判断

> platform-harness は正典リポジトリでありアプリのバージョン付けはないが、環流PRとしての完了評価を記録する。

**前提条件の確認**:
- [x] 全テスト通過(149件、ローカル品質ゲート全5チェック通過)
- [x] リントエラーなし(ruff / basedpyright)
- [x] リリースノートに記載すべき変更内容が整理されている(PR本文で軽量パス導入・4段検証増分化を説明)

**評価**:

| 観点 | 評価 |
|---|---|
| 今回の変更はユーザーにとって価値のあるまとまりか | Yes(小規模変更のIssue→PRサイクル短縮を正典で共有) |
| 未解決の重大バグはないか | なし |
| 適切なバージョン種別 | リリース不要(platform-harnessはアプリ配布物を持たない。PRマージで各派生プロジェクトが同期) |

**提案**:
PRを作成し、マージはユーザーの判断に委ねる。マージ後、派生プロジェクトへの汎用層同期(AGENTS.md)とdistill候補2〜6の再計画を次アクションとする。
