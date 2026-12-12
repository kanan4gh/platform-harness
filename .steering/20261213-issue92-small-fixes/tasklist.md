# タスクリスト

## 作業状態

- **状態**: active
- **状態更新日時**: 2026-12-13T08:40:00+09:00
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

## 8件の対応表

| # | 不備(要約) | 対応 | 直した場所 / 直さない理由 | 決定 |
|---|---|---|---|---|
| 1 | PRD の優先度とタスクの重要度の区別が、用語集のスキルにしかない | 直す | `.claude/skills/prd-writing/SKILL.md` の「3. 優先順位の明確化」 | design.md 決定1 |
| 2 | README.md を製品向けに書き換える時期がない | 直す | `docs/procedures/add-feature.md` の「プロダクトの道具の導入」の表 | 決定2 |
| 3 | 設計スキルの例が TypeScript と CLI だけ。PR テンプレートの例が配布物と別 | 一部を直す | PR テンプレート: `.claude/skills/development-guidelines/template.md`、`guides/process.md` を参照に。Web GUI の例: やらない(6スキルに対で足す大きな変更になる。PR 本文に理由を明記し、Closes #92 で閉じる。決定3) | 決定3 |
| 4 | `.playwright-mcp/` が `.gitignore` にない | 直す | `.gitignore`(変換なし) | 決定4 |
| 5 | 公開記録の置き場が template-distribution.md にない | 直す | `docs/procedures/template-distribution.md` の「公開記録」、`docs/procedures/derived-project-rollout.md` のフェーズ0の項目6、`distribution/template-manifest.json` の変換 | 決定5 |
| 6 | 実行bitの照合が空振りしている | 直す | `docs/procedures/template-distribution.md` の生成後の検証の項目4と公開記録の書式 | 決定6 |
| 7 | basedpyright がフックを型検査していない | 直す | `pyproject.toml` の `[tool.basedpyright]` | 決定7 |
| 8 | 文字コードの失敗でフックのリマインドが消える | 直す(再現済み) | `.claude/hooks/remind_tasklist_update.py` の `main` | 決定8 |

---

## フェーズ1: 設定とコード（実装フェーズ / ステップ5）

- [x] 項目7: `pyproject.toml` の basedpyright に `exclude` を明示し、存在しない `include` を外す
  - [x] `tests/lint/test_type_check_scope.py` を足す(設定が `.claude/hooks` を対象から外さないこと、`include` が存在すること)
    - 元の設定では3件とも落ち、`exclude` に `**/.*` を戻すとフックの検査が落ちることを確かめた
  - [x] `uv run basedpyright --verbose` の対象のファイル数と型のエラーの数を記録する
    - 前: `Auto-excluding **/.*`、`Found 31 source files`、0 errors
    - 後: `Auto-excluding` の行なし、`Found 33 source files`(+1 は `.claude/hooks/remind_tasklist_update.py`、+1 は新しいテスト `tests/lint/test_type_check_scope.py`)、0 errors。型のエラーは出なかったため、フックは変えていない
- [x] 項目8: フックの JSON を ASCII で出力する
  - [x] `tests/hooks/test_remind_tasklist_update.py` に、`PYTHONIOENCODING=ascii` でリマインドが出るテストを足す(直す前に落ちることを確かめる)
    - 直す前は4件(現在の Python と /usr/bin/python3 × ascii・latin-1)とも落ち、直した後は通った
- [x] 項目4: `.gitignore` に `.playwright-mcp/` を足す
  - [x] `tests/lint/test_tool_output_ignored.py` を足す(元の .gitignore で1件落ちることを確かめた)

## フェーズ2: 手順書と配布の変換（実装フェーズ / ステップ5）

- [x] 項目5: template-distribution.md の「公開記録」に置き場を書き、rollout のフェーズ0の項目6を参照に改める
  - [x] manifest に rollout の参照の変換を足し、既存の検査の対象に `docs/procedures/template-distribution.md` を足す
- [x] 項目6: template-distribution.md の生成後の検証の項目4と公開記録の書式に、実行bitのファイルの件数を足す
- [x] 項目2: add-feature 手順の「プロダクトの道具の導入」の表に README.md の行を足す

## フェーズ3: スキル（実装フェーズ / ステップ5）

- [x] 項目1: prd-writing の SKILL.md の「優先順位の明確化」に、重要度との区別と用語集のスキルへの参照を足す
- [x] 項目3: development-guidelines の template.md と guides/process.md の PR テンプレートの例を、`.github/pull_request_template.md` への参照に置き換える
- [x] 新しい2つのテストを manifest の `include_paths` に足す(計画で明示していなかった追加タスク。配布物は exact allowlist で、足さないと派生に届かない。計画の「派生への影響」はハーネスゾーンのテストとして派生で検出する前提だった)
- [x] 配布物を一時ディレクトリに生成し、変換の後の rollout・`.gitignore`・`pyproject.toml` に矛盾がないことを確かめる
  - scratchpad の clone に仮の tag を付けて生成した。rollout の項目6は正典の URL へのリンクになり、`docs/procedures/template-distribution.md` は配布物にない。`.gitignore` の末尾に `.playwright-mcp/`、pyproject は正典と同じ。実行bitのファイルは0件
  - 生成物を Git に初期化して `local_quality_gate.py` を実行: 6検査とも合格(pytest 337 passed、basedpyright は `Found 20 source files`・0 errors で `Auto-excluding` なし、チェックサムは比較87ファイルで同一)

## フェーズ4: 4段検証（ステップ6）

- [x] 段1: 静的検証(steering lint・外部有料自動化 lint も実行し、合格)
  - [x] `uv run pytest`(701 passed)
  - [x] `uv run ruff check .`(All checks passed)
  - [x] `uv run basedpyright`(0 errors。`--verbose` で33ファイル)
- [x] 段2: 実挙動検証
  - フック: 一時ディレクトリに active なステアリングを作り、`PYTHONIOENCODING=ascii`・`latin-1`・`cp1252` で `/usr/bin/python3` と現在の Python から5回起動した。直す前は出力が空、直した後はリマインドの JSON が出る。出力は ASCII だけ(非ASCIIのバイト0)で、JSON として読んだ `additionalContext` は `REMINDER` と同じ。この作業中にも、Claude Code の実際のセッションで、直した後のフックのリマインドが日本語で表示された
  - 型検査: `uv run basedpyright --verbose` で `Auto-excluding` の行が消え、33ファイル・0 errors
  - 配布: フェーズ3のとおり、生成物を観察し、品質ゲートを流した
  - 手順書(項目5): 改めた「公開記録」の置き場で `gh issue list --search "Template distribution record in:title"` を引き、v1.11.1 の記録(#89)の `template commit` の行に届くことを確かめた(読むだけ)
  - スキル(項目1・3)、手順書(項目2): 定義を実データで1回実行する対象がない(PRD・開発ガイドラインの作成、最初の機能の作業は、正典では行わない)。段4の文書レビューで確かめる
- [x] 段3: コードレビューと指摘対応
  - 2回目(`code-review feature/issue92-small-fixes`): 指摘1件(重要)。新しいテストはハーネスゾーンで同期で置き換わるが、検査する `pyproject.toml`・`.gitignore` は混在ゾーンで手で統合する。統合の前にゲートを流すと落ちる
    - 対応: 手順書は変えない。rollout では、`Merge manually` の統合(フェーズ3)がフェーズ4の検証とゲートより前にあり、落ちるのは統合を飛ばしたときだけである。それは計画で意図した「統合漏れの検出」に当たる。リリースノートの材料(「派生への影響」)に、3つの変更を一緒に統合することを書く
  - 1回目(`code-review main`)は、このブランチの差分ではなく main の台帳(`docs/derived-projects.md`、PR #94)をレビューした。指摘2件(重要): agentcore-work-neo の行が、凍結した neo に学習路の判断を待つと書いたままである。任意の状態から `excluded` への遷移で、開いた展開の Issue・PR の扱いが決まっていない。台帳は範囲外なので直さず、報告に回す。対象をブランチ名で指定して、やり直した
- [x] 段4: スペック準拠検証と指摘対応
  - implementation-validator: 準拠(低の所見のみ)。S-AC8 の件数(計画の時点の 31 → 32 と、実装の後の 33)を requirements.md に合わせた。S-AC12 は振り返りのフェーズで書く
  - doc-reviewer: 必須の指摘なし(4.2/5)。文書レビューの条件 S-AC1〜4・6・7・10・13 は合格、S-AC12 はステップ7で記載
    - P1 PR テンプレートの参照: 「配布物の」を外し、雛形に写るメタ指示(「ここに写さない」)を template.md から外した。足してよいが、検証の証跡と人の確認が必要な項目の節は残す、とした(`docs/procedures/derived-customization.md` の `.github/pull_request_template.md` の行と合わせる)
    - P1 公開記録の置き場: リポジトリ(`kanan4gh/platform-harness`)と、題名で検索して引くことを足した。継続更新の項目7の末尾に「確認の後、公開記録を残す」を足した(初回公開の項目8と対にする)
    - P2 README の時期: 名前・概要は最初の機能の作業で、セットアップ・使い方は道具を初めて入れる機能の作業で、と2段に分けた。setup-project 手順への参照の追加はしない(ステップ7の1が、既に「プロダクトの道具の導入」を参照している)
    - P2 優先度の参照先が用語集の例の中にある: 直さない。guide.md に指針だけの節を新しく作ると、用語集のスキルの構成を変えることになる。「同じ語を両方に使わない」は、prd-writing では規則、用語集では例として書かれ、指針の正は参照で1つに保てている
    - P3 実行bitの件数: 初回公開と継続更新では、GitHub 上の tree でも同じ件数になることを確かめる、と明確にした。継続更新の PR 本文の記載項目には足さない(件数は公開記録の書式にある)

## フェーズ5: 振り返りとドキュメント更新（ステップ7）

- [ ] 永続ドキュメントの更新要否を判断し、必要な更新とレビューを完了
- [ ] README類の更新要否を判断し、必要なら更新
- [ ] 派生への影響(リリースノートの材料)をまとめる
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

{リリース提案と理由}
