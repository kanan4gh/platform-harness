# タスクリスト

## 作業状態

- **状態**: complete
- **状態更新日時**: 2026-12-10T06:25:24+09:00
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

## フェーズ1: AGENTS.md（実装フェーズ / ステップ5）

- [x] 汎用層の推奨セットの節に置き場と「推奨セット以外も `docs/` 直下。一覧への登録は不要」を書く（決定5）
- [x] 汎用層の `design.md` の説明2か所を差分形式に合わせる（S-AC6）
- [x] 「品質ゲートと実機受け入れ」から `docs/external-automation-policy.md` を参照する（決定2）
- [x] 「記憶層の運用」を汎用層へ移す（決定3）
- [x] 「プロダクト固有層」の見出しと「永続的ドキュメント一覧」を削除する
- [x] 「初回セットアップ」を補足の「新しいプロダクトを始めるとき」へ統合する（決定3）
- [x] 補足の層の説明と、プロダクト固有層を指す行を直す（決定4）
- [x] `UPDATED` の日付を更新する

## フェーズ2: 手順書・アダプタ・manifest（実装フェーズ / ステップ5）

- [x] add-feature と validate-implementation の基準3の対象文書の定義を置き換える（決定1）。add-feature の「人の確認」の行も直す
- [x] derived-customization の修正箇所の一覧・文書一覧の段落・統合の規則を直す（決定9）
- [x] derived-project-rollout の「プロダクト固有層」「永続的ドキュメント一覧」の参照を直す（決定9）
- [x] distill の展開完了記録の語を直す（決定9）
- [x] setup-project の手順書と `.claude/commands/setup-project.md` の「AGENTS.mdのカスタマイズ」を直し、技術スタックの記入欄の注記を移す（決定7）
- [x] harness-guide のセットアップ手順3を削除し、番号を詰める（決定7）
- [x] `.kiro/skills/setup-project/SKILL.md` の本文を直す（frontmatter は変えない）
- [x] manifest の `transformations` から `derived-projects.md` の行の変換を外す（決定8）

## フェーズ3: テスト（実装フェーズ / ステップ5）

- [x] `test_lightweight_path_criteria.py` の文書一覧の検査を削除し、基準3の文言の検査を更新する（決定6）
- [x] `test_derived_project_rollout.py`・`test_distill_procedure.py`・`test_derived_customization.py` の落ちる検査を、変更に合わせて更新する

## フェーズ4: 4段検証（ステップ6）

- [x] 段1: 静的検証
  - [x] `uv run pytest`
  - [x] `uv run ruff check .`
  - [x] `uv run basedpyright`
  - [x] `python3 scripts/steering_lint.py` と `python3 scripts/metered_automation_lint.py`
- [x] 段2: 実挙動検証
  - [x] 参照の残りを grep で数える（S-AC5）: 残り2件。`tech-stack-switch.md` 30行（E2）と、derived-project-rollout の Outfit 初期 manifest（旧 CLAUDE.md の実在の節名）。どちらも design.md で例外とした箇所
  - [x] 配布物を一時ディレクトリに生成し、`docs/` に文書を1つ足してゲートを流す。変更前の配布物でも同じ操作をして比べる（S-AC4）: 一時ディレクトリに生成（`git init` 済み）。変更後は `docs/api-design.md` を足してもゲートが全緑（exit 0）。変更前は `test_agents_document_list_matches_the_docs_directory` の1件だけで落ちた
  - [x] 配布物で derived-customization の表の文書を1つずつ外し、落ちる検査を確かめる（決定9）: harness-guide と setup-project で書く5文書は有料自動化lint（と `test_metered_automation_lint.py`）だけで落ちる。external-automation-policy・derived-deviations・glossary は何も落ちない。更新後の表と一致
  - [x] `git diff main -- tests/` で追加したテスト関数がないことを確かめる（S-AC8）: 追加0件。削除2件、assert の置き換え3件
- [x] 段3: コードレビューと指摘対応
  - `/code-review medium`（ブランチ全体）: 重要1・軽微4
  - 重要: 旧版の AGENTS.md を持つ派生が E3 を待たずに同期すると、プロダクト固有層を守る規則がない → derived-customization の統合の規則に移行の規則（Merge manually。中身を永続的ドキュメントへ移してから節を消す）を1行置いた
  - 軽微: add-feature ステップ2（手順書と `.claude/commands/add-feature.md`）の「AGENTS.md で全体像を把握」を「規範を把握」「全体像は永続ドキュメント（概要はPRD）」に直した。`.claude/commands/setup-project.md` のステップ7に手順書と同じ1文を足した。tech-stack-switch 30行は E2 の範囲のため申し送りへ。記憶層を変えていた派生の扱いは申し送り3へ追記
  - 再検証（増分）: `uv run pytest tests/procedures` 398件通過、ruff 通過
- [x] 段4: スペック準拠検証と指摘対応
  - implementation-validator: 重大・中なし。軽微2件を修正(derived-customization の「落ちる検査」の確認日を追記、テストの空行)
  - doc-reviewer: S-AC1・2・3・5・6・7・9 すべて合格。軽微 F1(validate-implementation の定義に「Markdown」を追記して add-feature と揃えた)は修正。F2(`docs/` 直下の更新が基準3の対象になる副作用)は、変更前の一覧も `docs/` 直下と完全一致を強制していたため範囲は変わらない(design.md 決定1の理由に記載済み)として対応なし。F3(振り返りへの申し送りの参照)はステップ7で記録。F4(AGENTS.md の「6つ」の個数)は変更前からある記述で対応なし

## フェーズ5: 振り返りとドキュメント更新（ステップ7）

- [x] 永続ドキュメントの更新要否を判断し、必要な更新とレビューを完了
  - ステップ7での追加の更新は不要。永続ドキュメントで変えたのは `docs/harness-guide.md` だけで、ステップ5で変え、段3・段4のレビューを受けた。推奨セットの6文書は正典では空の雛形で、変える内容がない
- [x] README類の更新要否を判断し、必要なら更新
  - 不要。`README.md` にプロダクト固有層・文書一覧への参照はない
- [x] 実装後の振り返りを記録
- [x] 全テスト通過、lintエラーなし、リリース判断を記録
  - `uv run pytest` 676件通過、ruff・basedpyright 通過（2026-12-10 06:25）

> 上の全チェック完了後、`python3 scripts/steering_state.py finish --harness "Claude Code"`で`complete`へ遷移する。その後、add-featureステップ8で最終品質ゲートを1回実行する。ゲート失敗時は`resume`で`active`へ戻し、修正・再検証・振り返り更新・`complete`遷移をやり直す。

---

## 実装後の振り返り

### 実装完了日

2026-12-10

### 計画と実績の差分

**計画と異なった点**:

- 変更対象が11ファイルから12ファイルになった。段3の指摘で、add-feature ステップ2（「AGENTS.md でプロジェクトの全体像を把握する」）を読む側として `.claude/commands/add-feature.md` を追加した。節の名前で検索しても出ない「読む側」だった
- 決定9で「削除する」とした derived-customization の統合の規則の「プロダクト固有層」の行を、移行の規則（Merge manually）に置き換えた（段3の重要指摘）。E1 と E3 を同じ版で出す予定に頼らず、派生のプロダクトの情報を守るため
- AGENTS.md の `design.md` の説明は、依頼書の56行に加えて、同じ事実を書く「作業単位のドキュメント」の行も直した（計画どおり）

**新たに必要になったタスク**:

- 配布物の生成で、一時クローンの origin を GitHub の URL にする必要があった（生成スクリプトが origin を検査する）。また、一時ディレクトリをリポジトリとして初期化しないと `test_worktree_scan_exclusion.py` が落ちる（変更の前後とも同じ。ignore の解決がリポジトリを前提にするため）

**技術的理由でスキップしたタスク**:

- 該当なし

### 学んだこと

**技術的な学び**:

- 基準3の対象を「列挙」から「場所（`docs/` 直下）」で決める形にしても、判定の範囲は変わらない。一覧は実態との完全一致を強制されており、情報を持たない写しだった。写しをなくすと、それを守る検査と、派生の保守の手順もまとめてなくなる
- 配布物の実測（一時ディレクトリで文書を足す・外す）で、手順書の「落ちる検査」の表をそのまま確かめ直せた。変更前の配布物と比べると、差が一意に見える

**プロセス上の改善点**:

- WP-F の学び（節を読む側まで確かめる）に従い、検索を「プロダクト固有層」以外（「AGENTS.mdのカスタマイズ」等）にも広げたが、add-feature ステップ2は段3で初めて見つかった。節の「中身の種類」（プロダクトの情報）を前提にする記述は、節の名前でも手順の番号でも検索できない。「この節の中身を誰が読みに来るか」（例: プロダクトの概要を AGENTS.md に求める記述）で探す観点が要る
- 既存の派生の移行を後続の WP（E3）に送る設計でも、「同じ版で出す」という運用の前提に頼らず、移行期間の規則を最小限残すほうが安全だった

### 次回への改善提案

- E2: `tech-stack-switch.md` 30行の「文書一覧等の整合」を直す（この作業で検査をなくしたため）。AGENTS.md をハーネスだけにした後、manifest のゾーンを harness へ移す
- E3: 既存の派生の移行手順は、design.md「実装上の注意」の申し送り7項目を材料にする。derived-customization の統合の規則に置いた移行の行を、移行手順へ詳しくする
- 手順書の不備（直さずに記録）: 段3・段4の指摘で変更対象が増えたとき、requirements.md のパス判定（基準2の判定理由）を更新することを add-feature 手順が定めていない。今回は判定理由に追記した

### リリース判断

| 観点 | 評価 |
|---|---|
| ユーザー価値のあるまとまりか | No（波1の5つの WP をまとめて1つの価値になる） |
| 未解決の重大バグ | なし |
| 適切なバージョン種別 | リリース不要（v1.11.0 に含める） |

**提案**:

依頼書のとおり、この WP 単独ではリリースしない。波1（F・E1・E2・I・E3）をまとめて v1.11.0 とする。統合の規則に移行の行を置いたので、E3 の前に同期してもプロダクトの情報は失われない
