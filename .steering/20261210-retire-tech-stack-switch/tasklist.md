# タスクリスト

## 作業状態

- **状態**: complete
- **状態更新日時**: 2026-12-10T21:02:55+09:00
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
| 実装フェーズ（フェーズ1〜4） | ステップ5 |
| 4段検証 | ステップ6 |
| 振り返りとドキュメント更新 | ステップ7 |
| `complete`遷移・最終品質ゲート・PR | ステップ7終端・ステップ8（手順管理） |

技術的理由でタスクが不要になった場合だけ、取り消し線と具体的理由を付けて完了扱いにする。時間や難易度を理由に使わない。

---

## フェーズ1: AGENTS.md と add-feature 手順（実装フェーズ / ステップ5）

- [x] AGENTS.md: 層の見出しと冒頭の段落を改め、記入欄2つと HTML コメントを削除する（決定1）
- [x] AGENTS.md: 「ハーネスの道具（固定）」に前提の1文を足し、「アプリのテストの置き場」を移す（決定1・5）
- [x] AGENTS.md: 補足（層の説明、新しいプロダクトを始めるとき、技術スタックを変更するとき、汎用層を更新したとき、チームで使うとき）と、手順書の列挙を直す（決定1）
- [x] add-feature 手順: 「プロダクトの道具の導入」の節を置き、ステップ4から参照する。段1とステップ8の「技術スタック固有層」を直す（決定3・4）

## フェーズ2: 手順書・文書・アダプタ（実装フェーズ / ステップ5）

- [x] `docs/procedures/tech-stack-switch.md` を削除する（決定2）
- [x] setup-project 手順と `.claude/commands/setup-project.md` のステップ7を直す（決定4）
- [x] `.claude/commands/add-feature.md`・`.agents/skills/add-feature/SKILL.md`・`.claude/README.md` の段1・ゲートの記述を直す（決定3）
- [x] derived-customization・derived-project-rollout・distill を直す（決定10）
- [x] harness-guide.md を直す（決定8）
- [x] `docs/architecture.md`（雛形）のコメントを直す（決定12）

## フェーズ3: スキル・設定のコメント・manifest（実装フェーズ / ステップ5）

- [x] 設計スキル10ファイルの注記の参照先を直す（決定7）
- [x] repository-structure のテンプレート65行を AGENTS.md の節を指す形にする（決定5）
- [x] development-guidelines のテンプレートに「プロダクトの確認コマンド」の枠を足す（決定3）
- [x] `.devcontainer/devcontainer.json`・`postCreate.sh`・`.mcp.json.example`・`pyproject.toml` のコメントを直す（決定12）
- [x] manifest: include_paths・required_paths から外し、AGENTS.md と harness-guide.md を harness ゾーンへ移す（決定9）

## フェーズ4: テスト（実装フェーズ / ステップ5）

- [x] `test_tech_stack_neutrality.py` を決定11のとおり直す
- [x] `test_derived_customization.py`・`test_derived_project_rollout.py`・`test_distill_procedure.py` を変更に合わせて更新する

## フェーズ5: 4段検証（ステップ6）

- [x] 段1: 静的検証
  - [x] `uv run pytest`
  - [x] `uv run ruff check .`
  - [x] `uv run basedpyright`
  - [x] `python3 scripts/steering_lint.py` と `python3 scripts/metered_automation_lint.py`
  - 結果: pytest 671件通過、ruff・basedpyright（0 errors）・steering lint・有料自動化lint 通過
- [x] 段2: 実挙動検証
  - [x] 参照の残りを grep で数える（S-AC4）: 実質0。残る11行はすべて例外（AGENTS.md の UPDATED とテストの docstring の経緯、フィクスチャのステアリング名4行、implementation.md 657行の無関係な「記入欄」、harness-guide・add-feature の「切り替えを独立の作業にしない」の新しい文、Outfit の初期 manifest、derived-customization の移行の行）
  - [x] 配布物を一時ディレクトリに生成し、宣言との一致を観察して品質ゲートを流す。配布物の中で setup-project → harness-guide → add-feature の流れをたどる（S-AC5・S-AC6）: 一時クローン（origin を GitHub の URL、タグ `v0.0.0-e2test`）から生成。`docs/procedures/tech-stack-switch.md` は配布物にない。manifest の読み込みで `AGENTS.md`・`docs/harness-guide.md` のゾーンが harness。配布物を `git init` して品質ゲートが全緑。流れは setup-project ステップ7（手順書・Claude のアダプタ）→ harness-guide の「3.」→ AGENTS.md の補足の手順4 → add-feature ステップ4.1 → 「プロダクトの道具の導入」とつながり、切り替えの作業を求める記述はない。`.devcontainer/`・`.mcp.json.example`・`pyproject.toml` のコメントも同じ節を指す
  - [x] `git diff main -- tests/` で追加したテスト関数がないことを確かめる（S-AC8）: 追加0件。削除3件、名前の変更2件（中身は読む範囲・許可リストの更新）、assert の置き換え2件
- [x] 段3: コードレビューと指摘対応
  - `/code-review medium feature/retire-tech-stack-switch`（ブランチ全体）: 重要3件
  - 重要1: harness-guide.md を harness ゾーンへ移したのに、旧チェックリスト順6で派生が表に足したプロダクトの道具の行の移行の規則がない → derived-customization の統合の規則に移行の行を足した（`docs/architecture.md` へ移してから置き換える）
  - 重要2: 旧版の AGENTS.md に派生が書き足した約束（記入欄・プロダクト固有層以外）の移行の規則がない → 統合の規則に移行の行を足し、E1 の行の移し先に「エージェント向けの約束は `docs/development-guidelines.md`」を足した
  - 重要3: Claude Code のアダプタのステップ4.1（Plan への委譲の prompt）に「プロダクトの道具の導入」を計画に含める指示がない → `.claude/commands/add-feature.md` の prompt と箇条に足した。Codex・Kiro のアダプタは手順書を読む形で、ステップ4を写していないため変えない
  - 再検証（増分）: `uv run pytest tests/procedures tests/distribution` 428件通過、ruff 通過
- [x] 段4: スペック準拠検証と指摘対応
  - implementation-validator: 合格（重大・中なし）。軽微1（補足の「汎用層を更新したとき」の見出しの変更）は決定1の「層の語を直す」の範囲で、requirements.md の「追加」に記録済みのため対応なし。軽微2（決定4の「確認」を箇条にしていない）は、表の確認コマンドの行と段1の記述で足りるため対応なし
  - doc-reviewer: S-AC1・2・3・4・6・7・9 すべて合格
    - M1（Claude のアダプタのステップ4）: 段3の重要3と同じ。対応済み
    - M2（旧版の派生の移行の規則）: 段3の重要1・2と同じ。対応済み。tech-stack-switch.md の削除の扱い（申し送り3）は、派生が変えていなければ削除するだけで、移す中身がない。E3 の移行手順で扱うため、申し送りに残す
    - L2（repository-structure のテンプレートで「写さない」が派生の文書に出る）: 引用ブロックから外し、HTML コメントにした
    - L3（「本書の末尾」）: 「本書の「プロダクトの道具の導入」」に直した
    - L4（`.claude/README.md` の「上の節」）: add-feature 手順の節名に直した
    - L1（「指すだけ」の箇所のファイル例の列挙）: 例示として残す。規則の本文（対象と変える内容の表）は add-feature の1か所だけで、ほかは導入の時期を指すだけのため対応なし
    - L5（AGENTS.md 冒頭の「このセクションはそのままコピーする」）: E2 の範囲外。振り返りに記録する
    - L6（コンテナ再構築・MCP 再起動の確認、非 Python のテストの配置の記録先、中立の既定の宣言）: 確認は段1と品質ゲート、テストの配置は repository-structure の文書（プロジェクトの内容）で足りる。中立の既定は `test_tech_stack_neutrality.py` が守るが、規範の宣言はなくなった。振り返りに記録する
    - L7（`[build-system]` の記録）: どの派生も行う変更ではないため、記録する（Merge manually の変更）で意図どおり。対応なし

## フェーズ6: 振り返りとドキュメント更新（ステップ7）

- [x] 永続ドキュメントの更新要否を判断し、必要な更新とレビューを完了
  - ステップ7での追加の更新は不要。永続ドキュメントで変えたのは `docs/harness-guide.md` と `docs/architecture.md`（雛形のコメント）だけで、ステップ5で変え、段3・段4のレビューを受けた
- [x] README類の更新要否を判断し、必要なら更新
  - 不要。`README.md` に技術スタックの記入欄・切り替えの手順書への参照はない（`.claude/README.md` はステップ5で直した）
- [x] 実装後の振り返りを記録
- [x] 全テスト通過、lintエラーなし、リリース判断を記録
  - `uv run pytest` 671件通過、ruff・basedpyright 通過（2026-12-10 21:02）

> 上の全チェック完了後、`python3 scripts/steering_state.py finish --harness "Claude Code"`で`complete`へ遷移する。その後、add-featureステップ8で最終品質ゲートを1回実行する。ゲート失敗時は`resume`で`active`へ戻し、修正・再検証・振り返り更新・`complete`遷移をやり直す。

---

## 実装後の振り返り

### 実装完了日

2026-12-10

### 計画と実績の差分

**計画と異なった点**:

- 計画の承認の後、上位の補足を1点反映した（AGENTS.md の冒頭の段落に、エージェント向けのプロジェクト固有の約束の置き場 `docs/development-guidelines.md` を1文で示す。申し送り6を追加）
- add-feature の新しい節の置き場を「ステップ4の後」から「末尾（完了条件の前）」に変えた。ステップの番号の流れに割り込ませないため（design.md 決定4を更新）
- 段3の重要指摘3件で、derived-customization の統合の規則に移行の行を2つ足し、Claude Code のアダプタのステップ4.1に指示を足した。変更対象のファイル数は変わらない（28ファイル）
- テンプレートの参照先の検査に assert を1つ足しかけたが、新しい文言固定にあたるため実装中に外した

**新たに必要になったタスク**:

- なし（指摘対応は段3・段4の中で行った）

**技術的理由でスキップしたタスク**:

- 該当なし

### 学んだこと

**技術的な学び**:

- ゾーンを mixed から harness へ移すと、同期の初期案が Merge manually から Replace に変わる。混在ゾーンだった版で派生が書き足した内容は、記入欄のような「決まった節」だけでなく、表の行や任意の約束にも及ぶ。ゾーンを移すときは、「旧版で派生が書き足しえた場所」をすべて移行の行で受ける必要がある（今回は段3で、harness-guide の表と AGENTS.md の約束が漏れていた）
- 手順書に足した指示は、手順書を写しているアダプタ（Claude Code の Plan への委譲の prompt）にも要る。手順書を「読む」形のアダプタ（Codex・Kiro）には要らない。アダプタが手順書を写しているか、読むだけかで、追従の要否が決まる

**プロセス上の改善点**:

- E1・F の学び（節を読む側まで確かめる）に従い、grep の語を広げ、設定のコメントやスキルの注記まで計画に入れた。それでも、ゾーンの移動に伴う「同期の側」の影響（Replace で失われるもの）は段3で初めて見つかった。節の削除・移動だけでなく、manifest の宣言を変えるときは、derived-customization の統合の規則を読む側として確かめる観点が要る
- 調査は Explore に委ねず、メインで grep した。参照の範囲は依頼書が列挙していたため、委譲すると同じ検索の繰り返しになると判断した

### 次回への改善提案

- E3: design.md「実装上の注意」の申し送り7項目を材料にする。derived-customization の統合の規則に置いた移行の行（E1 の1行、E2 の3行）を、移行手順へ詳しくする
- 範囲外で見つけた不備（直さずに記録）:
  - AGENTS.md の冒頭のコメント「他のリポジトリへの移植時: このセクションはそのままコピーする」は、汎用層だけをコピーする前提の文。AGENTS.md 全体が harness ゾーンになったので、実態と合わない（段4 L5）
  - 「既定は特定のクラウドに結びつけない」の規範の宣言が、記入欄とともになくなった。中立は `test_tech_stack_neutrality.py`（配布しない）と devcontainer のコメントだけが守る。規範に1行残すかを決める（段4 L6）
- 手順書の不備（直さずに記録）: add-feature 手順は、ゾーンを変える変更のときに、derived-customization の統合の規則（移行の行）を確かめることを求めていない。E1・E2 ともに段3で見つかった

### 計測

- 開始 20:43、計画の提示 20:49 ごろ（/cost の記録で中断）、承認の後に再開、実装の完了 21:02。中断の時間は石原さんの /cost の記録と承認の時間で、作業の計測からは分けて扱う
- 承認ゲート: 1回（ExitPlanMode。/cost の記録のため2回中断し、3回目で承認）。修正の指示: 1件（上位の補足。承認と同時）
- AGENTS.md: 284行 → 261行。このステアリング: requirements 77行・design 152行・tasklist 170行（合計399行）

### リリース判断

| 観点 | 評価 |
|---|---|
| ユーザー価値のあるまとまりか | No（波1の5つの WP をまとめて1つの価値になる） |
| 未解決の重大バグ | なし |
| 適切なバージョン種別 | リリース不要（v1.11.0 に含める） |

**提案**:

依頼書のとおり、この WP 単独ではリリースしない。波1（F・E1・E2・I・E3）をまとめて v1.11.0 とする。統合の規則に移行の行を置いたので、E3 の前に同期しても、派生の記入欄・約束・表の行は失われない
