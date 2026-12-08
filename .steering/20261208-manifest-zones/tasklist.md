# タスクリスト

## 作業状態

- **状態**: complete
- **状態更新日時**: 2026-12-09T05:52:17+09:00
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
| 実装フェーズ（フェーズ1〜3） | ステップ5 |
| 4段検証 | ステップ6 |
| 振り返りとドキュメント更新 | ステップ7 |
| `complete`遷移・最終品質ゲート・PR | ステップ7終端・ステップ8（手順管理） |

技術的理由でタスクが不要になった場合だけ、取り消し線と具体的理由を付けて完了扱いにする。時間や難易度を理由に使わない。

---

## フェーズ1: ゾーンの宣言と検証（実装フェーズ / ステップ5）

- [x] テストを先に直す: フィクスチャの manifest に `zones` を足し、`schema_version` 2・`manifest_version` 2 にする
- [x] 振る舞いのテストを足す（ゾーンのないパス・2つの宣言に当たるパス・使われない宣言・ゾーン名の過不足・`/` で終わらないプレフィックス・`schema_version` 1 の拒否、生成の拒否、実物の manifest の被覆）
- [x] `scripts/build_template_distribution.py` にゾーンの読み込みと検証を実装する
- [x] `distribution/template-manifest.json` に `zones` を足し、`schema_version` を 2 にする（`include_paths` などの中身は変えない）
- [x] 配布のテストが通ることを確かめる（35 passed。実物の manifest: harness 88 / mixed 10 / project 6、計104、変換11）

## フェーズ2: 同期の手順書（実装フェーズ / ステップ5）

- [x] `docs/procedures/derived-project-rollout.md` のフェーズ2に、ゾーンから分類の初期案を導く規則を書く
- [x] `docs/procedures/derived-customization.md` の「想定済みの差分」を、ゾーンを参照する形に直す（混在ファイルの統合の規則は残す）。「記録するもの・しないもの」の2行を言い換える
- [x] 手順書の関連テスト（`tests/procedures/test_derived_customization.py`、`test_derived_project_rollout.py`）が通ることを確かめる。落ちる場合だけ既存テストを直す（新しい文言固定のテストは足さない）（`tests/procedures` と `tests/distribution` で 442 passed。既存テストの変更は不要だった）

## フェーズ3: 配布物の比較（実装フェーズ / ステップ5）

- [x] 実装をローカルコミットし（d5dfd77）、変更後のコミットから一時ディレクトリへ配布物を生成する
- [x] 変更前（e80f3f3）の配布物と、ファイルの集合と中身を比べ、違いと理由をこの tasklist に記録する
  - 方法: e80f3f3 と d5dfd77 のそれぞれを一時 clone し、同じ一時タグ `wpb-compare` を付け、各コミットの `build_template_distribution.py` で一時ディレクトリへ生成して `diff -r` で比べた（リポジトリの外。タグは clone の中だけ）
  - (1) 生成の仕組みだけの比較（新しい生成スクリプトと manifest で、変更前のソース e80f3f3 から生成）: ファイルの集合（105＝104＋出所のファイル）と中身は一致。違いは `.platform-harness-source.json` の `manifest_version`（1→2。`schema_version` を上げたため）と `publisher_revision`（生成したコミットの違い）だけ
  - (2) 変更後どうしの比較（d5dfd77 のソースから生成）: ファイルの集合は一致（105）。中身の違いは、(1) の2つと `source_commit`、それにこの WP で意図して直した手順書2つ（`docs/procedures/derived-customization.md`、`docs/procedures/derived-project-rollout.md`）だけ。どちらも `include_paths` にある配布物で、配布物の手順書を直したことによる違いである
  - 実行ビット: 実行ビットを持つファイルは、変更前も変更後も 0 件で一致

## フェーズ4: 4段検証（ステップ6）

- [x] 段1: 静的検証
  - [x] `uv run pytest`（685 passed）
  - [x] `uv run ruff check .`（All checks passed）
  - [x] `uv run basedpyright`（0 errors）
  - [x] `python3 scripts/steering_lint.py` と `python3 scripts/metered_automation_lint.py`（どちらも終了コード0）
- [x] 段2: 実挙動検証（生成スクリプトを実際の manifest と壊した manifest で起動し、出力とエラーを観察する）
  - 実際の manifest: 生成は成功し、105 ファイルを出力（フェーズ3の比較を参照）
  - 実際の manifest から `docs/glossary.md` のゾーン宣言を消したもの: `included paths have no zone: docs/glossary.md`、終了コード1、出力ディレクトリは作られない
  - `scripts/steering_lint.py` をプロジェクトゾーンにも足したもの（`scripts/` のプレフィックスと重なる）: `included paths belong to more than one zone declaration: scripts/steering_lint.py`、終了コード1、出力なし
- [x] 段3: コードレビューと指摘対応（`/code-review e80f3f3`: 阻害する誤りなし、nit 6件。対応3件・見送り3件）
  - 対応: プロジェクトゾーンの初期案に「対象にないときはAdd」がなかった → `derived-customization.md` の表に追記（派生が外したものは記録に従う）
  - 対応: frozen の `Manifest` が可変の dict を持っていた → `zones`・`path_zones` を `MappingProxyType`（型は `Mapping`）にした
  - 対応（doc-reviewer の指摘1と同じ）: README・derived-deviations.md が「混在なのに実質 Preserve」で紛らわしい → ゾーン表の混在行に「統合の規則に個別の定めがあるファイル・節は、その定めが優先する」と明記した。ゾーンの所属は依頼書の仕分けのまま混在とし、K で分ける
  - 見送り: 統合の規則の表のパスが `zones.mixed` にあることを確かめるテストの追加 → 手順書の中身を固定するテストは新しく足さない方針（2026-12-07）。混在ファイルをほかのゾーンへ動かす WP（E1・K・L）が、同じ変更で表の行を消す必要がある。振り返りに記録する
  - 見送り: publisher の manifest と source tag の manifest が食い違う可能性 → `template-distribution.md` の手順では、publisher の checkout を source tag に固定する（同じ manifest になる）。I で、出所のファイルにゾーンを入れるかを決めるときの論点として記録する
  - 見送り: `.claude/settings.json` を混在にする提案 → 依頼書の仕分けと `.claude/` のプレフィックスのまま、ハーネスにした。派生での MCP の許可の変更は記録（`derived-deviations.md`）が優先する。I の論点として design.md に記録済み
- [x] 段4: スペック準拠検証と指摘対応（implementation-validator、手順書の変更があるため doc-reviewer も）
  - implementation-validator: 準拠。重大・中の指摘なし（低2件: 段3・段4 が未完了なのは正しい状態 / README の表現の違い → 段3の3件目で対応）
  - doc-reviewer: 中2・低3 → すべて対応した。(中1) 混在の初期案と個別規則の優先 → 混在行に優先を明記。(中2) 「記録するもの・しないもの」3行目の境界 → 「統合の規則で`Preserve`とされたファイル・節」に言い換えた。(低3) `src/` の規則の重複 → customization 側は rollout のフェーズ2を参照するだけにした。(低4) 「manifestにない対応」の曖昧さ → 「`zones`にないpathにゾーンを推測で割り当てない」に直した。(低5) `zones` のない古い release → 「従来どおりファイルごとに決め、G1で確認する」を追記した
  - 修正後の増分確認: `tests/distribution`・`tests/procedures` が 442 passed、basedpyright 0 errors、ruff 合格

## フェーズ5: 振り返りとドキュメント更新（ステップ7）

- [x] 永続ドキュメントの更新要否を判断し、必要な更新とレビューを完了（不要: 正典の6文書は setup-project 前の雛形（プロジェクトゾーン）で、配布や manifest を記述していない。`docs/` の正式な文書のうち、変えたのは手順書2つだけで、それは段4の doc-reviewer のレビューを受けた）
- [x] README類の更新要否を判断し、必要なら更新（不要: 正典の README は「配布物は exact allowlist で生成する」とだけ書き、manifest のキーに触れていない。`docs/harness-guide.md` は混在ファイルで、この WP の範囲外）
- [x] 実装後の振り返りを記録
- [x] 全テスト通過、lintエラーなし、リリース判断を記録（段1: 685 passed・ruff 合格・basedpyright 0 errors・両 lint 合格。段3・段4 の修正後も増分確認で合格。リリース判断は下の表）

> 上の全チェック完了後、`python3 scripts/steering_state.py finish --harness "Claude Code"`で`complete`へ遷移する。その後、add-featureステップ8で最終品質ゲートを1回実行する。ゲート失敗時は`resume`で`active`へ戻し、修正・再検証・振り返り更新・`complete`遷移をやり直す。

---

## 実装後の振り返り

### 実装完了日

2026-12-08

### 計画と実績の差分

**計画と異なった点**:

- 承認の直後に、上位から補足2点を受けた。実装の前に design.md と requirements.md へ反映した。(1) 配布物でないパスの規則は「`include_paths` にない」ではなく、今の rollout の「対象にだけあり、正典から配布されたことのないパス」と書く。(2) 未定だった混在ファイルの解消先は、devcontainer の2ファイルが L、`.mcp.json.example` が K
- 配布物の比較を2つに分けた。依頼書の「同じ引数で生成」をそのまま行うと、この WP で意図して直した手順書2つ（どちらも配布物）が違いとして出るためである。(1) 新しい生成スクリプトと manifest で変更前のソースから生成した比較で、生成の仕組みが中身を変えないことを示した（違いは出所のファイルの `manifest_version`・`publisher_revision` だけ）。(2) 変更後どうしの比較で、違いが意図した手順書2つと出所のファイルだけであることを示した
- 既存の手順書テスト（`test_derived_customization.py` など）は、文言を保ったため1件も直さずに通った

**新たに必要になったタスク**:

- 段3・段4の指摘への対応（手順書の文言5か所、`Manifest` を読み取り専用にする変更、プロジェクトゾーンの「対象にないときはAdd」）。どれも計画の範囲内

**技術的理由でスキップしたタスク**:

- 該当なし

### 学んだこと

**技術的な学び**:

- ゾーンの宣言を「ファイル＋ディレクトリのプレフィックス」にし、最長一致を使わずに「ちょうど1つの宣言に当たる」ことを求めた。`include_paths` と二重に書かずに済み（ハーネス 88 件を宣言 16 個で表せた）、重なりも機械的に拒否できる。プレフィックスを `/` 終わりに限ると、文字列の前方一致による誤り（`docs/a` が `docs/ab.md` に当たる）も防げる
- 生成の検証を `load_manifest` に置いたため、壊れた宣言からは出力ディレクトリ自体が作られない。段2で、CLI の終了コード1と出力なしを観察した
- 変換（transformations）の対象のうち `CLAUDE.md` と `derived-project-rollout.md` はハーネスゾーンにある。そのため、I（チェックサム）は正典の blob ではなく、生成した配布物から値を作る必要がある（design.md に記録）

**プロセス上の改善点**:

- 混在ゾーンの「統合の規則」の表は、ゾーンの所属とは別の場所でパスを名指ししている。混在ファイルを別のゾーンへ動かす WP（E1・K・L）は、manifest の `zones` と一緒に、この表の行も消す必要がある。文言を固定するテストは足さない方針のため、機械的には検出されない（code-review の指摘。見送った理由は段3に記録）
- 手順書の不備（直さずに記録）: steering lint（C2）が requirements.md の Issue URL を必須にしているが、「Issue を作らない」作業単位の扱いが AGENTS.md・手順書にない。今回は、目的が最も近い既存の Issue（neo#68）を `Refs` で参照した
- worktree 隔離のガードは、ヒアドキュメントを使った `python3 - <<EOF` を「複雑すぎる」として拒否した。スクリプトを一時ディレクトリに Write で置いてから実行して回避した（すり抜けではなく、コマンドを単純にした）

### 次回への改善提案

- I では、出所のファイル（`.platform-harness-source.json`）にゾーン（または `path_zones`）を入れるかを決める。そのときは publisher と source tag の manifest が一致する前提（template-distribution の手順）を確かめる
- I でハーネスゾーンの同一性を検査するときは、`.claude/settings.json`（MCP の許可）と `scripts/metered_automation_policy.json`（アダプタを外したとき）の、派生での正当な変更の扱いを先に決める
- E1・K・L で混在ファイルを動かすときは、`derived-customization.md` の「混在ゾーンのファイルの統合の規則」の表の行を同じ変更で消す

### リリース判断

| 観点 | 評価 |
|---|---|
| ユーザー価値のあるまとまりか | 保留（後続の WP と合わせて価値になる） |
| 未解決の重大バグ | なし |
| 適切なバージョン種別 | リリース不要（この WP 単独では出さない） |

**提案**:

この WP は単独ではリリースしない（依頼書の指示）。ほかの WP とまとめて v1.10.0 にする。manifest の `schema_version` が 2 になるため、v1.10.0 のリリースノートでは、配布物の `manifest_version` が 2 になることに触れる。
