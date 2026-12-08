# 要求内容

## 概要

配布物のどのファイルがハーネスの持ち物で、どれがプロジェクトの持ち物か（ゾーン）を `distribution/template-manifest.json` の1か所に宣言する。派生の同期での分類（Preserve／Replace／Merge manually）を、ゾーンから導けるようにする。配布物の中身は変えない（WP-B、ハーネス改善）。

- **関連Issue**: Refs https://github.com/kanan4gh/project-uroboros-neo/issues/68 (この WP 用の Issue は作らない指示のため、目的が最も近い既存の Issue を参照する。Closes にしない)
- **使用ハーネス**: Claude Code
- **軽量パス**: 非適用

## パス判定（**通常パス・軽量パスのどちらでも必ず記載する**。基準の正は add-feature 手順のステップ4）

- [ ] 1. 既存パターンの踏襲のみで、新しいアーキテクチャ要素・新規依存を導入しない
- [ ] 2. 変更対象が3ファイル以下(テスト除く)
- [ ] 3. 対象文書(`AGENTS.md` とハーネスアダプタの規範記述・AGENTS.md プロダクト固有層が列挙する永続ドキュメント・`docs/procedures/` の手順書とテンプレート)の更新が不要
- [x] 4. データ形式・API契約の破壊的変更がない

**判定理由**（満たさない項目はその理由、記録例外を使った項目はその内容を書く）:

- 基準1: 満たさない。manifest に新しい宣言（`zones`）と、その検証の規則を足す。新規依存はない
- 基準2: 満たさない。テストを除いて4ファイル（`distribution/template-manifest.json`、`scripts/build_template_distribution.py`、`docs/procedures/derived-project-rollout.md`、`docs/procedures/derived-customization.md`）
- 基準3: 満たさない。同期の分類の決め方（手順そのもの）を、ゾーンから導く形に変える。記録例外に当たらない
- 基準4: 満たす。manifest は正典だけにあり、配布されない（読むのは正典の生成スクリプトと、同期の実行者）。`schema_version` を 2 に上げるが、生成スクリプトと manifest を同じ変更で直すため、壊れる利用者がいない。配布物の `.platform-harness-source.json` の `manifest_version` は 1 → 2 になる（値の変化。キーの形は変わらない）

結論: 通常パス（基準1〜3を満たさない）。

## G3受け入れの要否

- **判定: 不要**
- 変えるのは、配布の manifest、配布の生成スクリプト、そのテスト、同期の手順書2つ、ステアリングの記録である。スキル・エージェント・コマンドの定義メタデータ、`.claude/settings.json` 等の権限・フック・承認ポリシー、フックの定義・登録は変えない。G3 が観察する対象（表示・実読込・承認境界・Stop挙動）は変わらない

## 背景

- 改善の方針（2026-12-07 決定）: SSoT（1つの事実＝1か所）を設計の根幹に置き、ハーネスの文書とプロジェクトの文書を完全に分ける。派生プロジェクトの作業で、ハーネス由来のファイルが変わらない状態を目指す
- いま、同期の分類は同期のたびにファイルごとに決めている。分類の初期案は `docs/procedures/derived-customization.md` の「想定済みの差分」の表にパスの一覧として書かれており、配布の範囲の正（manifest の `include_paths`）と別の場所にある
- 後続の WP が、この宣言を前提にする: E1（AGENTS.md の縮小）、I（ハーネスゾーンがリリースと同一であることを、チェックサムで確かめる）、K（.gitignore・README などの分離）

## ユースケースの軸

同期の実行者が、同期元 release の manifest を見るだけで、配布物の各ファイルがどのゾーンに属し、同期の分類の初期案が何かを決められる。

## 実装対象の機能

### 1. ゾーンの宣言（manifest）
- manifest に `zones`（`harness`／`project`／`mixed`）を足し、`schema_version` を 2 にする
- 各ゾーンは、ファイル単位の `paths` と、ディレクトリ単位の `prefixes`（`/` で終わる）で宣言する
- 配布物にないプロジェクトのパス（`src/` など）は宣言しない。手順書は、今の rollout の規則（「対象にだけあり、正典から配布されたことのないパス」は `Preserve`）を使い、それがプロジェクトの持ち物だと書く

### 2. 宣言の検証（生成スクリプト）
- `load_manifest` が、`include_paths` のすべてがちょうど1つの宣言に当たることを検査する（ゾーンのないパス、2つの宣言に当たるパスを拒否する）
- 使われていない宣言（`include_paths` にないパス、どのパスにも当たらないプレフィックス）も拒否する

### 3. 同期の分類をゾーンから導く（手順書）
- `derived-project-rollout.md` のフェーズ2に、ゾーンから分類の初期案を導く規則を書く。派生ごとの記録（`docs/derived-deviations.md`）が優先する今の規則は保つ
- `derived-customization.md` の「想定済みの差分」を、パスの一覧から、ゾーンを参照する形に直す。混在ゾーンのファイルの統合の仕方は、規則として残す

## 受け入れ条件

### ゾーンの宣言と検証
- [ ] ゾーンが manifest の1か所に宣言され、`include_paths` 104 件のすべてが、ちょうど1つのゾーンに属する(確認方法: 自動テスト)
- [ ] ゾーンのないパス、2つの宣言に当たるパスを、生成（`load_manifest` と `build_distribution`）が拒否する(確認方法: 自動テスト)

### 配布物の不変
- [ ] 変更前（e80f3f3）と変更後で、同じ引数で配布物を生成し、ファイルの集合と中身が一致する。違い（`.platform-harness-source.json` の `manifest_version`・`source_commit`・`publisher_revision`）は理由を記録する(確認方法: エージェントの実機操作)

### 同期の手順書
- [ ] 同期の手順書が、分類をゾーンから導く形になっていて、ゾーンのパスの一覧を再掲していない(確認方法: 人の確認)
- [ ] 文書の文言を固定するテストを、新しく足していない(確認方法: 人の確認)

### 共通
- [ ] G3 の要否を手順の基準で判定し、理由を記録している(確認方法: 人の確認)
- [ ] `uv run python3 scripts/local_quality_gate.py --steering 20261208-manifest-zones` が全緑(確認方法: 自動テスト)

## 成功指標

- 後続の WP I が、manifest の `zones` だけでハーネスゾーンのファイルの集合を得られる
- 手順書からパスの一覧が消え、ゾーンの所属の正が manifest の1か所になる

## スコープ外

以下はこの WP では行わない:

- 混在ファイルの分離（AGENTS.md・harness-guide.md は E1、.gitignore・README・derived-deviations.md は K、pyproject.toml・uv.lock は L）と、それらの中身の変更
- `include_paths`・`required_paths`・`forbidden_*`・`transformations` の中身の変更（変換とゾーンの関係で気づいたことは記録だけ）
- `tech-stack-switch.md`（E2）、PRD のテンプレート（D）、add-feature.md の確認方法（H）
- `docs/derived-projects.md` の古い記述（A2 で見つかったもの）
- `.claude/settings.json` とリリース

## 参照ドキュメント

- `docs/procedures/template-distribution.md` - 配布の手順
- `docs/procedures/derived-project-rollout.md` - 同期の手順
- `docs/procedures/derived-customization.md` - 派生のカスタマイズ
