# 要求内容

> **差分形式で書く**: 永続文書(PRD・機能設計など)に書いてあることは書き写さず、ID と場所で参照する。ここに書くのは、ステアリングに固有の情報(パス判定・G3・確認方法)と、今回の範囲の差分だけである。

## 概要

add-feature の軽量パスと、それを選ぶためのパス判定の仕組み(4基準・記録例外・検証の縮約・エスカレーション)を廃止し、パスを1つにする(WP-N。波2の最初の WP)。廃止する前のテンプレートで書く。

- **関連Issue**: https://github.com/kanan4gh/platform-harness/issues/95
- **使用ハーネス**: Claude Code
- **軽量パス**: 非適用

## パス判定（**通常パス・軽量パスのどちらでも必ず記載する**。基準の正は add-feature 手順のステップ4）

- [x] 1. 既存パターンの踏襲のみで、新しいアーキテクチャ要素・新規依存を導入しない
- [ ] 2. 変更対象が3ファイル以下(テスト除く)
- [ ] 3. 対象文書の更新が不要(対象文書の定義と記録例外の条件は、add-feature 手順ステップ4の基準3にある)
- [x] 4. データ形式・API契約の破壊的変更がない

**判定理由**:

- 基準1: 満たす。消すのが中心で、lint の C1 の条件を既存の状態の解析(`TasklistContext.effective`)で書き直すだけ。新しい依存・仕組みはない
- 基準2: 満たさない。テストを除いて16ファイル
  - 正典と手順書: `AGENTS.md`、`docs/procedures/add-feature.md`、`docs/procedures/validate-implementation.md`、`docs/procedures/steering.md`、`docs/procedures/review-docs.md`、`docs/procedures/derived-customization.md`
  - テンプレートと見本: `docs/procedures/templates/requirements.md`、`.steering/example/requirements.md`
  - アダプタの本文: `.claude/commands/add-feature.md`、`.claude/README.md`、`.agents/skills/add-feature/SKILL.md`、`.kiro/skills/add-feature/SKILL.md`、`.kiro/agents/implementation-validator.md`、`.agents/skills/steering/SKILL.md`、`.kiro/skills/steering/SKILL.md`
  - lint: `scripts/steering_lint.py`
  - テスト: `tests/lint/test_steering_lint.py`(更新)、`tests/adapters/test_kiro_adapter.py`(既存の文言の検査を手順の変更に合わせて更新)、`tests/procedures/test_lightweight_path_criteria.py`(削除)
- 基準3: 満たさない。手順書・正典・テンプレートが定める手順そのもの(パスの選び方、検証の縮約、ステアリングのファイル構成)を変える
- 基準4: 満たす。完了済みのステアリングは、design.md がなくても lint を通る(履歴を読めることを保つ)。requirements.md の節と項目(パス判定・使用ハーネス・G3 の2項目)が減るが、lint はそれらを読まない

結論: **通常パス**(基準2・3を満たさない)。

## G3受け入れの要否判定

- **判定**: 不要
- **理由**: 変えるのは、手順書・テンプレート・正典の本文、アダプタの本文(コマンド・スキル・Kiro のエージェントの指示文)、lint とテストである。frontmatter・ファイル名・配置、`.claude/settings.json`、フックは変えない。`.claude/agents/implementation-validator.md` の frontmatter の `description` に軽量パスの記述が残るが、frontmatter は範囲外のため変えない(変えると G3 が要る)。`.kiro/agents/implementation-validator.md` は frontmatter のない指示文の本文だけを変える

## 背景

石原さんの決定(2026-12-13)と依頼書(WP-N)による。実測と理由は #95 の本文にある(軽量パスは 2026-08-29 が最後、基準3はハーネスの改善ではほぼ満たせない、判定の仕組みの維持のコストが省ける量より大きい)。

計画の提示の後、上位から補足が3点届いた(石原さんの期待: requirements.md を「要求」に集中させる)。テンプレートの書き方の説明を手順書の1か所へ移す、「使用ハーネス」を requirements.md から外す、G3 を「不要」なら理由1行で済む形にする。design.md の決定9〜11で扱う。

計画の時点(main 84101bf = v1.11.3)で、実物を次のように確かめた。

- 正典で design.md のない完了済みのステアリングは8件(2026-07-24〜2026-08-29)。すべて `- **軽量パス**: 適用` を宣言している
- `tests/procedures/test_lightweight_path_criteria.py` は、v1.11 で配布から外れている(`distribution/template-manifest.json` にない)。manifest の変更は要らない
- 「基準3の対象文書」は、文書レビューの区分・段4・ステップ7・review-docs・derived-customization・AGENTS.md・Codex と Kiro のスキル・`.claude/README.md` が参照している。パス判定を消しても、文書レビューを行う文書の範囲として要る
- 既定の品質ゲート(`--steering` なし)は、最新のステアリングを完了検査の対象にする
- requirements.md の「使用ハーネス」を読む機構はない(lint・steering_state.py が読むのは tasklist の作業状態)。読むのは AGENTS.md の併用規約・steering.md の再開・Codex と Kiro の steering スキルの記述と、Kiro のスキルの文言を固定する既存のテストだけ
- テンプレートの説明を参照するのは、add-feature ステップ4の4・5と validate-implementation の手順だけ

## 対象

- **要求の出どころ**: Issue #95・依頼書(WP-N)
- **対象の ID**: なし

## 範囲の差分

- **追加**: 依頼書の「中身を変えてよいもの」の一覧になかった次の6ファイル。最初の4つは軽量パスまたは「基準3の対象文書」に触れていて、残すと参照の切れた記述になるため。残りの2つは補足の決定10による
  - `docs/procedures/review-docs.md`(段4の対象を「基準3の対象文書」で定めている)
  - `docs/procedures/derived-customization.md`(`docs/` 直下の文書が「軽量パス基準3の対象文書」になると書いている)
  - `.claude/README.md`(アダプタの説明。ステアリングのファイル構成と、段4の doc-reviewer の起動条件)
  - `.steering/example/requirements.md`(配布する記入例。テンプレートに合わせる。過去のステアリングではない)
  - `.agents/skills/steering/SKILL.md`、`.kiro/skills/steering/SKILL.md`(再開時に requirements.md の使用ハーネス欄へ追記する、という記述)
- **除外**: 過去のステアリングの中身(宣言行を含む)、アダプタの frontmatter(`.claude/agents/implementation-validator.md` の `description` を含む)、`.claude/settings.json`、フック、`docs/ideas/`(下書き。過去の考察の記録)、design.md・tasklist.md のテンプレートの説明(補足の範囲は requirements.md だけ)、#93 の残り、配布テンプレートの変更、リリース、派生プロジェクトの変更。見つけた場合は直さずに記録する
- **今回だけの条件**:
  - **S-AC1**: 手順書・アダプタ・テンプレート・サブエージェントの定義・lint から、軽量パスとパス判定の仕組み(4基準・記録例外・検証の縮約・エスカレーション・「通常パス」という言い回し)がなくなっている。残すものは理由が tasklist.md にある
  - **S-AC2**: 既存のステアリング(軽量パスを宣言したもの、design.md がないもの)が、正典の steering lint と品質ゲートで落ちない。新しいステアリング(active・paused、または完了検査の対象)では design.md を求める。これを確かめるテストがある
  - **S-AC3**: G3 の判定の手順が、パス判定を消した後も add-feature 手順ステップ4の1か所で読める。G3 の判定を参照する手順(derived-project-rollout・derived-customization・アダプタ)からたどれる
  - **S-AC4**: 範囲の広がりの検証が、段4(validate-implementation)の観点として1か所にある
  - **S-AC5**: 「対象文書」の定義が add-feature 手順ステップ4の1か所にあり、参照する手順・アダプタがそこを指している。同じ事実を2か所に書いていない(手順書とアダプタの分担を守る)
  - **S-AC6**: 文書の文言を固定するテストを新しく足していない
  - **S-AC7**: 配布物の版(変換の後)でも矛盾がない。配布物に、消したテストへの参照が残っていない
  - **S-AC8**: 派生への影響(既存のステアリングの扱い、requirements.md の節が減ること、lint の変化)を、リリースノートの材料として tasklist.md にまとめている
  - **S-AC9**: G3 の要否と、契約テストの基準に当たるかを、手順の基準で判定し、理由を記録している
  - **S-AC10**: ローカル品質ゲートが `--steering` を付けて全緑
  - **S-AC11**: requirements.md のテンプレートが記入欄だけで、書き方の説明は steering 手順の1か所にある。説明を参照していた手順がそこを指している。G3 は「不要」なら理由1行で書く形になっている
  - **S-AC12**: 使用ハーネスの記録先が tasklist.md(作業状態と作業履歴)に一本化され、requirements.md に使用ハーネスを書く手順が正典・手順書・アダプタに残っていない

## 確認方法

キー(対象の ID または `S-AC`)ごとに確認方法を決める。区分と使える条件の正は add-feature 手順ステップ4の「受け入れ条件の確認方法」にある。「人の確認」の条件は承認後の実行を止めず、PR本文の「人の確認が必要な項目」でマージ前に人が確認する。

| キー | 確認方法 | 確かめること(条文は書き写さない) |
|---|---|---|
| S-AC1 | 文書レビュー | `git grep -n -E "軽量パス|通常パス|パス判定|記録例外"` を、`.steering/` の日付付きディレクトリと `docs/ideas/` を除いて実行し、残りが tasklist.md の「残すもの」と一致すること |
| S-AC2 | 自動テスト | `tests/lint/test_steering_lint.py` の C1 のテスト(完了済みで design.md なしは通る、宣言行があっても読まない、active・paused・完了検査の対象では design.md を求める。requirements.md は旧い形(宣言行・パス判定・使用ハーネス・G3 の節あり)と新しい形の両方を使う)。正典の `.steering/` 全体で `scripts/steering_lint.py` が通ること |
| S-AC3 | 文書レビュー | add-feature 手順ステップ4の G3 の項目と、それを参照する箇所の番号・言い回しが合っていること |
| S-AC4 | 文書レビュー | validate-implementation の観点1に範囲の広がりの検証があり、ほかに同じ規則がないこと |
| S-AC5 | 文書レビュー | 「対象文書」の定義の置き場と、参照する側(review-docs・derived-customization・AGENTS.md・アダプタ)の言い回し |
| S-AC6 | 文書レビュー | `git diff main -- tests/` に、文書の文言を固定する新しいテストがないこと |
| S-AC7 | 自動テスト | 実物の manifest で変換をかける既存のテスト(`tests/distribution/`)が通ること。変換の後の配布物を `git grep` して、`test_lightweight_path_criteria` への参照がないこと(段2で観察する) |
| S-AC8 | 文書レビュー | tasklist.md の「派生への影響」の節 |
| S-AC9 | 文書レビュー | この requirements.md の G3 の判定と、design.md の決定6(契約テストの基準)。決定9〜11も契約テストの基準に当たらないこと(承認ゲート・外部書き込み・秘密情報・ガード・外部自動化のどれも変えない) |
| S-AC10 | 自動テスト | `uv run python3 scripts/local_quality_gate.py --steering 20261214-retire-lightweight-path`(ステップ8で実行) |
| S-AC11 | 文書レビュー | テンプレートに引用ブロック・説明文がないこと。steering.md の小節と、それを参照する add-feature・validate-implementation の言い回し。G3 の項目の形と add-feature ステップ4の2の記録の規則が合っていること |
| S-AC12 | 文書レビュー | `git grep -n "使用ハーネス"` の残りが tasklist・状態遷移・中断記録に関するものだけであること。既存の `tests/adapters/test_kiro_adapter.py` の更新が通ること(段1) |
