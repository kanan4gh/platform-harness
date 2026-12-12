# 設計書

> **決定事項だけを書く**: 永続文書(機能設計・アーキテクチャ・リポジトリ構造など)にある構成は書き写さず、参照する。実装の順序は tasklist.md のフェーズの順で表し、ここには書かない。

## 決定事項

### 決定1(項目1): 優先度と重要度の区別は、PRD のスキルの「優先順位の明確化」に1か所だけ置き、指針の正は用語集のスキルとする

- **決定**: `.claude/skills/prd-writing/SKILL.md` の「### 3. 優先順位の明確化」(P0/P1/P2 の定義の直後)に、次の趣旨の注意を1つ足す。優先度は機能の順位であり、プロダクトが扱うデータの属性(例: タスクの重要度)に同じ語を使わない。区別の指針は、用語集のスキルの `guide.md`(「2. 具体例を含める」の重要度と優先度の例)を正とする。template.md と、SKILL.md のほかの箇所(:250・:263・:357)には足さない
- **理由**: PRD の機能に優先度を付けるのはこの節で、PRD の段階で衝突に気づける。指針を写さずに参照すれば、同じ事実が2か所にならない
- **却下案**: template.md の各機能の「優先度」の行に注記を足す — 雛形が派生の PRD に写るため、注記が派生の文書に残る。同じ注記が3か所になる
- **更新が要る永続文書**: なし

### 決定2(項目2): README.md を製品向けに書き換える時期は、add-feature 手順の「プロダクトの道具の導入」の表に1行で書く

- **決定**: `docs/procedures/add-feature.md` の「プロダクトの道具の導入」の表に、`README.md` の行を足す。中身は、最初の機能の作業で、配布物の雛形の文面を製品の名前・概要(PRD の概要に合わせる)・セットアップ・使い方に書き換える、とする。setup-project 手順には書かない
- **理由**:
  - README.md のセットアップと使い方は、プロダクトの道具(言語・依存・起動方法)が決まってからでないと書けない。道具は最初の機能の作業で入れる(同じ節の原則)ので、同じ時期に書けば、決まっている内容だけを書ける
  - setup-project は6つの永続文書を1つずつ承認する手順で、README.md はそこに含まれない。足すと、承認ゲートのない変更を PR に混ぜるか、7つ目の承認を足すことになる
  - 同期では README.md は Preserve(`docs/procedures/derived-customization.md`)で、派生が書き換えた中身は保たれる。この表は、派生で変える混在ゾーンのファイルを並べた表で、README.md も混在ゾーンに当たる
- **却下案**: setup-project のステップ7で、PRD の概要から README.md の概要だけを書く — セットアップ・使い方は書けず、README の書き換えが2つの時期に分かれる。上の承認ゲートの問題もある
- **更新が要る永続文書**: なし

### 決定3(項目3): PR テンプレートの例は、配布物の `.github/pull_request_template.md` への参照にする。Web GUI の例は足さない(直さない)

- **決定**: `.claude/skills/development-guidelines/template.md` の「**PRテンプレート**」のコードブロックを、`.github/pull_request_template.md` を使い、本文の構成はそのファイルを正としてここに写さない、という参照に置き換える。`guides/process.md` の「プルリクエストのテンプレート」の例(Issue が挙げていない2つ目の写し)も、同じ参照に置き換える
- **理由**: 写しが2つあり、どちらも配布物の PR テンプレートと項目が違う(ローカル品質ゲート・対話型実機受け入れ・人の確認が必要な項目がない)。開発ガイドラインがこの例を写すと、派生の文書と実際の PR テンプレートが食い違う
- **Web GUI の例を足さない理由**: 設計スキルのテンプレートの例は、TypeScript と CLI の例を「例であり既定ではない」と注記して使っている(`tests/procedures/test_tech_stack_neutrality.py` の注記の検査)。Web GUI の例を足すには、6つのスキルの guide.md・template.md の例(画面・コンポーネント・E2E テスト等)を対で足すことになり、この WP の「1件ごとの変更は小さい」の範囲を超える。例の不足は利用者の読み替えで補える。計画の承認(2026-12-13)で、石原さんが「やらない」とし、PR 本文に理由つきで明記して #92 は Closes #92 で閉じると決めた
- **却下案**: template.md の例を配布物のテンプレートの内容に合わせて直す — 写しのままで、次に配布物を変えたときにまた食い違う
- **更新が要る永続文書**: なし

### 決定4(項目4): `.gitignore` に `.playwright-mcp/` を足す。変換は要らない

- **決定**: 正典の `.gitignore` に、playwright MCP の出力の置き場として `.playwright-mcp/` を1行足す(コメント付き)。manifest の変換は足さない
- **理由**: `.gitignore` に配布時の変換はなく(`transformations` に項目がない)、正典の行がそのまま配布物に入る。派生は混在ゾーンとして手で統合する(`docs/procedures/derived-project-rollout.md` の Merge manually)。playwright MCP は配布物の `.mcp.json.example` にはないが、利用者がユーザー設定(プラットフォーム層)で使い(このセッションでも接続されている)、add-feature の段2がブラウザー自動操作の手段に挙げている。正典でも派生でも、作業ツリーの同じ置き場に出力する
- **却下案**: playwright MCP の設定で出力先を作業ツリーの外にする — MCP の設定はユーザー設定かプロダクト固有の層にあり、ハーネスが決められない。無視の1行で足りる
- **更新が要る永続文書**: なし

### 決定5(項目5): 公開記録の置き場と題名の形は template-distribution.md の「公開記録」だけに書き、rollout はそこを参照する

- **決定**:
  - `docs/procedures/template-distribution.md` の「公開記録」の「関連Issueまたはsteeringへ」を、source release ごとの Issue(題名「Template distribution record: vX.Y.Z」。vX.Y.Z は source release の tag)へ残す、に改める。ロールバックの記録は、戻した配布物の source release の Issue に残す
  - `docs/procedures/derived-project-rollout.md` のフェーズ0の項目6の「releaseごとのIssue「Template distribution record: vX.Y.Z」の`template commit`の行」を、置き場と題名の形は `docs/procedures/template-distribution.md` の「公開記録」を参照し、その `template commit` の行で引く、という形に改める
  - template-distribution.md は配布物に入らない(`forbidden_paths`)。配布物の rollout がパスで参照しないよう、manifest に `replace_exact_once` の変換を1件足し、正典の GitHub の URL へのリンクにする(台帳の参照と同じ形)
  - 既存のテスト `test_real_manifest_removes_references_to_canonical_only_documents` の確認対象に、`` `docs/procedures/template-distribution.md` `` を足す
- **理由**: 依頼書のとおり、題名の形を2か所に書かない。同期の手順は、同期元の release の手順書を正典の tag から読む(rollout のフェーズ0の項目6)ので、正典では参照先を読める。配布物では、ほかの正典だけの文書(台帳)と同じく URL に変換する
- **却下案**:
  - rollout に題名の形を残し、template-distribution.md にも書く — 2か所になる
  - 正典の rollout に URL を直接書く — 正典のほかの参照はパスで書き、配布物で変換する形にそろえている
- **更新が要る永続文書**: なし

### 決定6(項目6): 実行bitの照合は残し、実行bitのファイルの件数を記録する

- **決定**: template-distribution.md の「配布物の生成とローカル検証」の項目4に、生成物のうち実行bit(mode 100755)のファイルの件数を記録し、0件ならそう書く、と足す。初回公開の項目4と継続更新の項目5の照合も同じとする(この1か所で述べ、ほかは変えない)。公開記録の書式に `executable files: N件` の行を足す
- **理由**:
  - 照合そのものは、生成機構が mode を保つことを確かめるもので(`test_build_uses_tagged_blobs_applies_transforms_and_preserves_mode` が仕組みを検査している)、将来、実行bitのスクリプトを足したときに意味を持つ。やめると、そのときに照合を足し直す必要がある
  - 件数を記録すれば、照合が空振りしていることが記録から読める(v1.11.1 の記録では「すべて 100644」と補足に書いていた)
- **却下案**: 照合をやめる — 上の理由。`git ls-files -s` で mode が 100644 だけの今は害がないが、将来の変更で黙って抜ける
- **更新が要る永続文書**: なし

### 決定7(項目7): basedpyright の `exclude` を明示して、ドットで始まるディレクトリの自動除外をやめる。存在しない `include` を外す

- **決定**: `pyproject.toml` の `[tool.basedpyright]` に `exclude = ["**/node_modules", "**/__pycache__"]` を足す(既定の自動除外3つのうち `**/.*` だけを外す)。`include` から、存在しない `.codex/hooks` と `.kiro/hooks` を外す。ruff の `include` は変えない
- **理由**:
  - basedpyright(pyright)は、`exclude` を指定しないときだけ `**/node_modules`・`**/__pycache__`・`**/.*` を自動で除外する。`exclude` を明示すれば自動除外はなくなり、`include` の `.claude/hooks` が対象になる。版による違いは `--verbose` の `Auto-excluding` の行と `Found N source files` で確かめる
  - 自動除外をやめると、存在しない `include` のパスは終了コード3(設定の誤り)になる。この2つは Git の管理下にファイルがなく(`.steering/20261129-remind-hook-fixes/` で確認済み)、今までは自動除外で隠れていた
  - ruff は glob の `include` で、存在しなくても失敗せず、ドットで始まるディレクトリも対象にしている(`ruff check --show-files` でフックが対象)。変える理由がない
  - テストは `pyproject.toml` の設定を読み、(a) `exclude` が明示されている、(b) どの `exclude` の形もフックのパスに当たらない、(c) `include` のパスがすべて存在する、を確かめる。basedpyright をテストから起動しないのは、品質ゲートが同じものを毎回実行しているため
- **却下案**:
  - `include` を `.claude/hooks/remind_tasklist_update.py` のようにファイルで書く — 自動除外は `include` のファイルにも効くので直らない(計画の時点で試し、31ファイルのままだった)
  - `exclude` に `**/.venv` 等を足す — 今の `include` の下にない。必要になった派生が足せばよい
- **更新が要る永続文書**: なし
- **型のエラー**: 計画の時点で0件。出た場合は、エラーを消す最小の変更にとどめ、フックの設計は見直さない

### 決定8(項目8): フックの JSON を ASCII で出力する

- **決定**: `.claude/hooks/remind_tasklist_update.py` の `json.dumps(result, ensure_ascii=False)` を `json.dumps(result)` にする(非ASCII文字は `\uXXXX` で書かれる)
- **理由**: 出力が ASCII だけになるので、標準出力の文字コードにかかわらず書き込みが失敗しない。JSON として読んだ後の文字列は同じで、Claude Code に渡る内容は変わらない(G3 不要の根拠)。標準ライブラリだけで、Python 3.9 でも動く
- **却下案**: `sys.stdout.buffer` へ UTF-8 で書く — 読む側が UTF-8 で復号することに頼る。`sys.stdout.reconfigure(encoding="utf-8")` も同じ。ASCII なら復号の文字コードに頼らない
- **更新が要る永続文書**: なし

## 新しい依存

なし

## 実装上の注意

- 項目5の変換の `old` は、rollout の中で1回だけ現れる文字列にする(`replace_exact_once`)。既存の変換(台帳の参照)と同じ行を変えないので、適用の順序は問わない
- 7 で `pyproject.toml` を変えても、`uv.lock` は変わらない(依存を変えないため)
