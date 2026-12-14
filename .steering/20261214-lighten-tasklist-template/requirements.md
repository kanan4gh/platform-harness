# 要求内容

## 概要

tasklist.md のテンプレートから、どのステアリングでも同じ手順の説明を外して記入欄中心にし、説明は steering 手順の1か所に置く(WP-P6)。軽くする前のテンプレートで書く。

- **関連Issue**: https://github.com/kanan4gh/platform-harness/issues/93 (Refs。新しい Issue は作らない。依頼書の指示)

## G3受け入れの要否判定

- **G3受け入れ**: 不要: 変えるのはテンプレート・記入例・手順書・アダプタのコマンドの本文・テストだけで、frontmatter・ファイル名・配置、`.claude/settings.json`、フックは変えない

## 背景

WP-N(PR #100、v1.12.0)で requirements.md のテンプレートを記入欄だけにした(81行→32行)。2026-12-14 の計測で、tasklist.md のテンプレートは v1.9.0 から117行のままで、3つのテンプレートでいちばん大きい。どのステアリングでも同じ説明が、作るたびに写される。石原さんの方針(ステアリングを本来の目的に集中させる)に合わせ、requirements.md と同じ考え方で軽くする。

計画の時点(main 76b1813 = v1.12.0)で、実物を次のように確かめた。

- `scripts/steering_lint.py` と `scripts/steering_state.py` は、「タスク管理の原則」「フェーズとadd-featureステップ」の節・表・文言を読まない。読むのは「作業状態」「作業履歴」「中断記録」「## 実装後の振り返り」と、チェックボックスとプレースホルダーだけ
- `steering_state.py` は作業履歴を「`## 作業履歴` から次の `## ` 見出しまで」とみなす(`HISTORY_SECTION_PATTERN`)。原則の節を消して `---` を残すと、`---` が履歴の中身に入る
- 本物のテンプレートで lint と `steering_state.py` を通すテストはない(テストは合成した tasklist を使う)
- テンプレートの説明を参照しているのは add-feature 手順ステップ4の5(「テンプレートの『フェーズとステップの対応』」。実物の見出しは「フェーズとadd-featureステップ」で、名前が合っていない)と、Claude のコマンドの同じ箇所だけ。validate-implementation・distill・Codex と Kiro のスキル・フックは参照していない
- フェーズとステップの対応は、add-feature 手順ステップ4の5の括弧書きにもある(同じ事実の2か所目)
- 振り返りの小見出し(太字のラベル)を読む機構はない。distill が読むのは `### ` の見出し(「計画と実績の差分」「学んだこと」「次回への改善提案」)、lint の C4 と `finish` が読むのは `## 実装後の振り返り`
- テンプレートの文言を固定する既存のテストは `tests/procedures/test_add_feature_ordering.py` の2つ(`### フェーズとadd-featureステップ` の有無を見る)

## 対象

- **要求の出どころ**: 依頼書(WP-P6)・Issue #93(SSoT の追跡)
- **対象の ID**: なし

## 範囲の差分

- **追加**: `tests/lint/test_steering_state.py`(本物のテンプレートと旧い形で lint と状態遷移を確かめるテストを足す。文言は固定しない)
- **除外**: design.md のテンプレート、振り返りの見出しの構成、過去のステアリング、アダプタの frontmatter・`.claude/settings.json`・フック、リリース、派生プロジェクト、配布テンプレート。`.claude/README.md` の設計思想の要約(フェーズとステップの対応を1文で書いている)は、テンプレートを参照していないため直さず記録する
- **今回だけの条件**:
  - **S-AC1**: tasklist.md のテンプレートから、どのステアリングでも同じ手順の説明がなくなり、説明は手順書の1か所にある(行数の前後を記録する)
  - **S-AC2**: 既存のステアリング(説明の節を持つもの)と、新しいテンプレートで作ったものが、steering lint と `steering_state.py` で落ちない。これを確かめるテストがある
  - **S-AC3**: 移した説明を読みに来る側の参照が、移した先を指している
  - **S-AC4**: 振り返りの見出しの構成が変わっていない
  - **S-AC5**: 同じ事実を2か所に書いていない(フェーズとステップの対応は add-feature 手順の1か所)
  - **S-AC6**: 文書の文言を固定するテストを新しく足していない
  - **S-AC7**: 配布物の版(変換の後)でも矛盾がない
  - **S-AC8**: G3 の要否を手順の基準で判定し、理由を記録している
  - **S-AC9**: ローカル品質ゲートが `--steering` を付けて全緑

## 確認方法

| キー | 確認方法 | 確かめること |
|---|---|---|
| S-AC1 | 文書レビュー | テンプレートに引用ブロック・HTML コメント・説明の節がないこと。steering.md の小節「tasklist.md の書き方」。`wc -l` の前後を tasklist.md に記録する |
| S-AC2 | 自動テスト | `tests/lint/test_steering_state.py` に足すテスト(本物のテンプレートと、旧い説明の節を足した形の両方で、pause → resume → finish が通り、作業履歴の記録が最初のフェーズより前に入り、lint の違反がないこと)。正典の `.steering/` 全体で `scripts/steering_lint.py` が通ること |
| S-AC3 | 文書レビュー | `git grep` で、テンプレートの移した節の名前(「タスク管理の原則」「フェーズとadd-featureステップ」「フェーズとステップの対応」)が、過去のステアリング以外に残っていないこと |
| S-AC4 | 自動テスト | 既存の `test_example_steering_follows_the_current_templates` と `test_template_phase_headings_declare_their_owning_step`(見出しの順)。`git diff` で振り返りの節に変更がないこと(段4で見る) |
| S-AC5 | 文書レビュー | フェーズとステップの対応が add-feature 手順ステップ4の5にだけあり、steering.md はそこを参照していること |
| S-AC6 | 文書レビュー | `git diff main -- tests/` に、文書の文言を固定する新しいテストがないこと(既存のテストから、移した文言の検査を外すのは更新) |
| S-AC7 | 自動テスト | 実物の manifest で変換をかける既存のテスト(`tests/distribution/`)が通ること。変換の後の配布物で、テンプレート・記入例・steering.md の参照が合っていることを段2で観察する |
| S-AC8 | 文書レビュー | この requirements.md の G3 の判定 |
| S-AC9 | 自動テスト | `uv run python3 scripts/local_quality_gate.py --steering 20261214-lighten-tasklist-template`(ステップ8で実行) |
