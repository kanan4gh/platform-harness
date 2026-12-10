# タスクリスト

## 作業状態

- **状態**: active
- **状態更新日時**: 2026-12-11T05:53:41+09:00
- **使用ハーネス**: Claude Code

## 作業履歴

### 中断記録: 2026-12-11T05:48:19+09:00

- **使用ハーネス**: Claude Code
- **完了済みの範囲**: フェーズ1の1〜2つ目(生成器の記録、harness_checksum_lint.py とそのテスト。tests/distribution と新テストは55件通過)
- **未コミット変更**: scripts/build_template_distribution.py、scripts/harness_checksum_lint.py(新規)、tests/distribution/test_template_distribution.py、tests/scripts/test_harness_checksum_lint.py(新規)、ステアリング3ファイル(すべて未コミット)
- **再開位置**: フェーズ1の3つ目: local_quality_gate.py に6つ目の検査を足す
- **中断理由**: ユーザーの中断指示

### 再開記録: 2026-12-11T05:53:41+09:00

- **使用ハーネス**: Claude Code
- **再開位置**: 上位の補足2の反映(正典の見分け方・記録の形の約束)、その後フェーズ1の3つ目
- **再開理由**: 上位からの追加の指示で再開

## タスク管理の原則

- `active`: 作業系列が継続中。未完了を許容する
- `paused`: 意図的な中断。有効な中断記録がある場合に未完了を許容する
- `complete`: 全タスクと振り返りが完了。未完了を許容しない
- 完了・技術的スキップは実態に合わせて即時記録する
- 「今日はここまで」はスキップではなく`scripts/steering_state.py pause`で記録する
- 最終品質ゲート、コミット、G3受け入れ記録、push、PRはチェックボックスにしない

### フェーズとadd-featureステップ

| フェーズ | 消化するステップ |
|---|---|
| 実装フェーズ（フェーズ1〜3） | ステップ5 |
| 4段検証 | ステップ6 |
| 振り返りとドキュメント更新 | ステップ7 |
| `complete`遷移・最終品質ゲート・PR | ステップ7終端・ステップ8（手順管理） |

---

## フェーズ1: 記録の生成と検査（実装フェーズ / ステップ5）

- [x] `scripts/build_template_distribution.py` が harness ゾーンのチェックサムを `.platform-harness-source.json` に書く(決定1・2)。`tests/distribution/test_template_distribution.py` を更新し、記録の範囲と内容のテストを足す
- [x] `scripts/harness_checksum_lint.py` を作る(決定3・4)。`tests/scripts/test_harness_checksum_lint.py` に振る舞いのテスト(一致・書き換え・欠落・ファイルとディレクトリの記録・節の記録・正典のスキップ・記録なしの失敗・不正な path)を書く
- [x] 正典の見分け方を、目印のファイル `.platform-harness-canonical` に変え、`is_canonical` の1か所にまとめる(決定3、上位の補足2)。目印のファイルを足し、テストを合わせる
- [x] `scripts/local_quality_gate.py` に6つ目の検査を足し、`tests/scripts/test_local_quality_gate.py` を合わせる

## フェーズ2: 配布の範囲（実装フェーズ / ステップ5）

- [x] `distribution/template-manifest.json`: 文書の検査6ファイルを `include_paths` から外し、新しい検査とそのテストを足す。新しい検査を `required_paths` に、目印のファイルを `forbidden_paths` に足す(決定3・5)
- [x] 配布のテストが通ることを確かめる(ゾーンの宣言は変えない)(37件通過。include_paths 103→99)

## フェーズ3: 文書（実装フェーズ / ステップ5）

- [x] `docs/procedures/derived-customization.md`: 新しい節「ハーネスゾーンの同一性の検査」に、記録の形(`harness_checksums`)と差分の記録の読み方を定義する(決定4・8)。修正箇所の一覧から、配布しなくなったテストを外す(決定4・5)
- [x] `docs/procedures/derived-project-rollout.md`: `Replace`・`Add` のコピー元を同期元 release の配布物にする(フェーズ2の行)、記録の置き換え、配布から外れた path の扱い、検査が落ちたときの直し方(決定6)
- [x] `docs/procedures/template-distribution.md`: 検証項目1に記録の確認(決定7)
- [x] `AGENTS.md`: 品質ゲートの検査の列挙と必須コマンド(決定7)
- [x] 手順書の変更で落ちる既存の文言の検査を、変更に合わせて更新する(新しい文言の検査は足さない)(落ちたのは `test_derived_customization.py` の「記録を Replace と読める行がない」の2件。検査は正しく、足した文が記録の削除と Replace を同じ行に並べていたため、文を分けて直した。テストは変えていない。全690件通過)

## フェーズ4: 4段検証（ステップ6）

- [x] 段1: 静的検証
  - [x] `uv run pytest`(690件通過)
  - [x] `uv run ruff check .`
  - [x] `uv run basedpyright`(0 errors)
- [x] 段2: 実挙動検証(S-AC2〜S-AC5: 一時クローンから配布物を生成し、一時コピーで検査と品質ゲートを観察。件数の計測)
  - 生成: 一時クローン(origin を GitHub の URL、ローカルコミット cf7acf8 にタグ `v0.0.0-itest`)から生成。100ファイル(include_paths 99 と記録1)。記録は harness ゾーンの85ファイルを持ち、変換のある `AGENTS.md` などを含めて生成物と一致。外した6ファイル・`.platform-harness-canonical`・manifest は配布物にない(S-AC1・S-AC5)
  - 派生のコピー(`git init`、origin は配布テンプレートの GitHub の URL): 品質ゲートの6検査が全緑(pytest 328件、比較85ファイル)。`docs/procedures/steering.md` を書き換えると、検査が「変更: docs/procedures/steering.md」と直し方を出して落ち、記録すると通った。標準エラーが要約より先に出たため、要約の後で標準出力を flush するよう直した(S-AC2)
  - `.kiro/` を消すと9ファイルが「欠落」で落ち、`.kiro/` を記録すると通った(除外10ファイルを表示)。ほかの検査(有料自動化lint、Stop フックの検査)が落ちるのは、カスタマイズの手順書の一覧のとおりで、この条件の範囲外(S-AC3)
  - 旧版の派生(task3b の `.platform-harness-source.json`、v1.9.0)の記録を置いたコピーでは、「harness_checksums がない(source_tag: v1.9.0)」と取り込み方を出して落ちた。正典では「スキップ」を表示して成功(S-AC4・S-AC10)
  - 件数: 正典で外した6ファイルは73件が収集される。配布される文書の検査は、関数の数で 86→13、pytest の収集数で配布物 93(正典の作業ツリーでは同じ3ファイルで95。ガードの検査が、配布物にある文書の数だけ増えるため)
  - v1.10.0 の配布物(105ファイル)との差: 100ファイル。この WP で -6(外したテスト)、+2(`scripts/harness_checksum_lint.py`、`tests/scripts/test_harness_checksum_lint.py`)。ほかに E2 で `docs/procedures/tech-stack-switch.md` が -1。内容の変更は F・E1・E2 の分を含む
  - 上位の計測スクリプト(harness_metrics.py)はこのマシンになく、pytest と関数の数で数えた
- [ ] 段3: コードレビューと指摘対応
- [ ] 段4: スペック準拠検証と指摘対応

## フェーズ5: 振り返りとドキュメント更新（ステップ7）

- [ ] 永続ドキュメントの更新要否を判断し、必要な更新とレビューを完了
- [ ] README類の更新要否を判断し、必要なら更新
- [ ] 実装後の振り返りを記録
- [ ] 全テスト通過、lintエラーなし、リリース判断を記録

> 上の全チェック完了後、`python3 scripts/steering_state.py finish --harness "Claude Code"`で状態を遷移する。その後、add-featureステップ8で最終品質ゲートを1回実行する。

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
