# 設計書

## 決定事項

### 決定1: AGENTS.md の記入欄2つを削除し、層の名前「技術スタック固有層」をなくす

- **決定**:
  - 「プロダクトの技術スタック（記入欄）」と「プロダクトの確認コマンド（記入欄）」、冒頭の HTML コメントを削除する
  - 層の見出し「# 技術スタック固有層」を「# ハーネスの道具と運用」に改め、冒頭に1段落だけ置く。内容は、プロダクトの技術スタックは `docs/architecture.md`、プロダクトの確認コマンドは `docs/development-guidelines.md` が正で本書に写さないこと、道具の設定は add-feature 手順の「プロダクトの道具の導入」で入れること。あわせて、エージェント向けのプロジェクト固有の約束（例: 会社の機密・社外秘は扱わない）も `docs/development-guidelines.md` に書くことを1文で示す（上位の補足。AGENTS.md が harness ゾーンになると、派生が約束を書く場所がなくなるため。新しい節や規則は足さない）
  - 「ハーネスの道具（固定）」「ハーネスの必須コマンド」「PR・リリースフロー」は残す。「ハーネスの道具（固定）」に、tech-stack-switch.md の「前提」の要点（プロダクトが Python 以外でも、`pyproject.toml` の dev 依存・`uv.lock`・`scripts/` を削除しない）を1文で足す
  - 補足は、「汎用層と技術スタック固有層からなる」を「ハーネスの内容だけを持ち、プロジェクトの内容は書かない」に改める。「新しいプロダクトを始めるとき」の手順4（切り替え）を削除し、手順5（add-feature）に「道具の設定はその機能の作業に含める」を足す。「技術スタックを変更するとき」は「`docs/architecture.md` を更新し、設定は機能の作業で変える。本書は変えない」にする。「チームで使うとき」「汎用層を更新したとき」の層の語を直す
  - 汎用層の手順書の列挙（123行）から `tech-stack-switch` を外す
- **理由**: E2 の後は AGENTS.md の中身がすべてハーネスの規則になる。「技術スタック固有層」の名前を残すと、派生がまた書き足す場所に見える。見出しは2つの中身（道具と、PR・リリースの運用）を表す名前にする
- **却下案**: (a) 層の名前を残す — 上の理由で誤読を招く。(b) 残る節を汎用層へ入れて1層にする — 汎用層の「ハーネス中立」の性格（道具を特定しない）と、Python・uv の具体名が混ざる。見出しを分けておけば足りる
- **更新が要る永続文書**: なし（AGENTS.md は規範で、この作業で変える）

### 決定2: `tech-stack-switch.md` は廃止（削除）し、中身を次へ移す

| 中身 | 行き先 |
|---|---|
| 前提（ハーネスの道具とプロダクトの技術スタックの区別） | AGENTS.md「ハーネスの道具（固定）」（決定1） |
| いつ行うか・チェックリスト順1〜7 | add-feature 手順の新しい節「プロダクトの道具の導入」（決定4）。順1（記入欄）と順6（harness-guide の表）はなくす |
| 「Python 以外の検査は品質ゲートに含まれない」 | 同じ節と、確認コマンドの置き場（決定3） |
| 記録の範囲（derived-deviations） | derived-customization の既存の行（決定10）を指す |
| アプリのテストの置き場 | AGENTS.md（決定5） |
| 付録（AWS の例） | 削除（決定6） |

- **理由**: 独立の作業でなくなると、手順書として残す中身がない。縮小して残すと、AGENTS.md・add-feature と同じ事実を3か所目に持つ
- **却下案**: 縮小して「プロダクトの道具の導入」などの名前で残す — 中身は add-feature の計画・実装で使うもので、add-feature から別文書へ飛ばす理由がない。manifest の required_paths の差し替えも要る
- **更新が要る永続文書**: なし

### 決定3: プロダクトの確認コマンドの正は `docs/development-guidelines.md` とし、テンプレートに枠を置く

- **決定**: add-feature 段1・アダプタ・`.claude/README.md` は「`docs/development-guidelines.md` に書いたプロダクトの確認コマンド（ローカル品質ゲートに含まれない検査）があれば、それも実行する」と書く。development-guidelines のテンプレートの「開発環境セットアップ」に「### プロダクトの確認コマンド」の枠を足す（なければ「なし」と書く旨のコメント付き）
- **理由**: add-feature ステップ5は、すでに development-guidelines.md の規約に従って実装する。確認コマンドは開発の手順で、技術の選定（architecture.md）ではない。枠がないと、段1が読みに行く場所が派生ごとにばらつく
- **却下案**: `docs/architecture.md` に置く — 選定の文書に運用のコマンドを混ぜる。枠を置かない — 置き場が決まらず、段1が見つけられない
- **更新が要る永続文書**: なし（正典の `docs/development-guidelines.md` は空の雛形。テンプレートは設計スキル側）

### 決定4: 切り替えの代わりに、add-feature 手順に「プロダクトの道具の導入」の節を置く

- **決定**: add-feature 手順の末尾(完了条件の前)に節を1つ置き、ステップ4の計画から参照する(ステップの番号の流れに割り込ませないため)。中身:
  - 時期: 機能がプロダクトの道具（言語・依存・設定ファイル・コンテナ・MCP）を初めて必要とするとき、または `docs/architecture.md` の技術スタックを変えたとき、その機能の作業に設定を含める。独立の作業にしない
  - 対象（その機能に要るものだけ）: `pyproject.toml`（`[project]` の `name`・`description`、basedpyright の `include` へのアプリのディレクトリ、パッケージにするなら `[build-system]`。`uv lock`）、プロダクトの設定ファイル、プロダクトの生成物の除外（`.gitignore`）、`.devcontainer/`（ハーネスの道具の導入は残す）、`.mcp.json.example`（有効化・許可を変えると G3 の対象）、確認コマンド（決定3）
  - 記録: derived-customization の基準に従う
  - 確認: 段1でハーネスの必須コマンドと確認コマンドを実行する
- setup-project の手順書（ステップ7）とアダプタ、harness-guide、AGENTS.md の補足は、この節を指すだけにする
- **理由**: 設定は、それを使うコードと一緒に入れれば、`src` の include や `[build-system]` のように「その時点で決められない」ものがなくなる（R1'b の不備）。add-feature は手順の1か所で、どのハーネスも読む
- **却下案**: (a) architecture-design スキルに書く — スキルは Claude Code だけのアダプタで、設計の時点では設定を入れない。(b) setup-project の最後に入れる — setup-project は文書だけを作る作業で、コードがない時点では同じ不備が残る
- **更新が要る永続文書**: なし

### 決定5: 「アプリのテストの置き場」は AGENTS.md の「ハーネスの道具と運用」に置く

- **決定**: tech-stack-switch.md の節を、AGENTS.md の「ハーネスの必須コマンド」の後へ移す（規則の箇条はそのまま。最後の「配置は `docs/repository-structure.md` に書く」は「この規則は派生の文書に写さず、ここを参照する」に改める）。repository-structure のテンプレート65行は、規則の理由を写さず AGENTS.md の節を指すだけにする
- **理由**: ハーネスのテストと同居するための約束で、プロダクトにかかわらず常に効く。AGENTS.md はどのハーネスも毎回読む。テンプレートが理由まで書くと、派生の永続文書に写される（#68: task3b で12回）
- **却下案**: (a) development-guidelines のスキル — Claude Code だけで、テンプレート経由で派生の文書に写る。(b) 別の手順書を作る — 手順ではなく規則で、読む機会が減る。(c) add-feature 手順 — 機能の作業のときしか読まれず、repository-structure の設計で参照しにくい
- **更新が要る永続文書**: なし

### 決定6: 付録（AWS の例）は削除する

- **決定**: どこへも移さない。`test_tech_stack_neutrality.py` の AWS の許可リストを空にし、配布物のどこにも AWS の語がない状態を検査する（既存の検査の更新）
- **理由**: 特定のクラウドの例は、派生の `docs/architecture.md` に書くプロジェクトの内容である。中立の既定を守る検査が、許可の例外なしで単純になる。中身は Git の履歴（`git show 37032e6:docs/procedures/tech-stack-switch.md`）で読める
- **却下案**: (a) architecture-design のスキルへ移す — Claude Code だけのアダプタに特定のクラウドを入れ、設計の既定に見える。(b) `docs/ideas/` へ移す — 配布されず、派生の利用者には届かないので、残す意味が薄い
- **更新が要る永続文書**: なし

### 決定7: 設計スキルの注記は、10ファイルそれぞれに残し、参照先を `docs/architecture.md` だけにする

- **決定**: 「(AGENTS.md 技術スタック固有層、`docs/architecture.md`)」を「(`docs/architecture.md`)」に直す。注記を1か所に集めることはしない
- **理由**: 注記は、TypeScript のコード例を持つファイルごとに「例である」と示すもので、`test_typescript_examples_are_marked_as_examples` がファイルごとに求めている。各ファイルは単独で読まれる。写しているのは「正は architecture.md」という参照だけで、事実（技術スタックの中身）は写していない
- **却下案**: SKILL.md に1か所だけ置く — ガイド・テンプレートを直接開いたときに注記が見えず、既存の検査も変える必要がある
- **更新が要る永続文書**: なし

### 決定8: harness-guide.md の表はハーネスの道具だけにし、プロダクトの道具は architecture.md を指す

- **決定**: 「含まれるツール」の表は今の5行（すべてハーネスの道具か汎用の道具）のまま、後の説明を「プロダクトの道具は `docs/architecture.md` に書き、この表には足さない」に改める。「このテンプレートについて」の切り替えの項目、「3. プロジェクトをセットアップ」の記入欄の文、「4. 技術スタックを切り替える」を削除し、「5」を「4」に詰める。「前提条件」は変えない（プロダクトの行はない）
- **理由**: 表にプロダクトの道具を足す運用が、混在ゾーンになる理由だった
- **却下案**: 表をなくす — 利用者が最初に何が入っているか分からなくなる
- **更新が要る永続文書**: `docs/harness-guide.md`（この作業で変える）

### 決定9: manifest は、`tech-stack-switch.md` を外し、`AGENTS.md` と `docs/harness-guide.md` を harness ゾーンへ移す

- **決定**: `include_paths` と `required_paths` から `docs/procedures/tech-stack-switch.md` を外す（ゾーンは `docs/procedures/` の接頭辞なので変えない）。`zones.mixed.paths` から `AGENTS.md` と `docs/harness-guide.md` を外し、`zones.harness.paths` へ足す
- **理由**: 2つとも、E2 の後はプロジェクトの内容を持たない。配布時の変換（AGENTS.md 2件、harness-guide.md 1件）は、正典の `docs/ideas/` へのリンクを URL に置き換えるもので、配布物の中身を決めるだけである。ゾーンは同期の分類（harness は Replace）を決めるもので、同期は配布物（変換済み）を元にするため、変換後の内容で置き換わり矛盾しない
- **却下案**: (a) AGENTS.md を mixed のまま残し E3 で移す — 旧版の記入欄の扱いは移行の行（決定10）で守れるため、待つ理由がない。(b) harness-guide.md は mixed に残す — プロダクトの内容がなくなり、残す理由がない。派生が外した・変えた場合は、ほかの harness のファイルと同じく `docs/derived-deviations.md` の記録が優先する
- **更新が要る永続文書**: なし

### 決定10: derived 系の手順書と distill は、新しい置き場を指し、旧版の記入欄には移行の行を置く

- **決定**:
  - derived-customization:
    - 冒頭の「技術スタックの切り替えは…に従う」を、add-feature の「プロダクトの道具の導入」を指す文にする
    - 「修正箇所の一覧」: `.devcontainer/` の行から AGENTS.md の参照を外す（AGENTS.md に開発環境の記述がなくなる）。`docs/harness-guide.md` の行から切り替えチェックリストの文を外す。「残す（中身は書き換えてよい）」は「残す」にする（harness ゾーンへ移るため、変えたら記録する）
    - 「記録するもの・しないもの」の「切り替えチェックリストの順2で…」の行を、「プロダクトの道具の導入で、どの派生も行う `pyproject.toml` の変更」に言い換える（記録しない範囲は変えない）
    - 統合の規則: 記入欄の行（Preserve）を、旧版の AGENTS.md の記入欄2つのための移行の行（Merge manually。中身を `docs/architecture.md`・`docs/development-guidelines.md` へ移してから節を消す。移し終えるまで正典の版で上書きしない）に置き換える。表の前の文を「混在ゾーンのファイルと、旧版の AGENTS.md の節の統合の規則。ここに定めがあれば、ゾーンの初期案に優先する」に改める（AGENTS.md が harness ゾーンへ移っても、E1 の行とあわせて効くように）
  - derived-project-rollout: 11行・141行の「技術スタック固有層」を「技術スタック（永続的ドキュメント）」に、155行・240行の配置先を「技術スタックは `docs/architecture.md` へ」に直す。232行（Outfit パイロットの初期 manifest）は旧 `CLAUDE.md` の実在の節名なので残す
  - distill: 「技術スタック層候補(AGENTS.md技術スタック固有層へ)」を「技術スタック候補(永続的ドキュメントへ。`docs/architecture.md`・`docs/development-guidelines.md`)」に、展開完了記録の「残した技術スタック固有層・アダプタ差分」を「残したアダプタ差分」にする
  - （段3・段4の指摘で追加）統合の規則に2行を足し、E1 の行の移し先を補う。AGENTS.md と harness-guide.md が harness ゾーン（Replace）になるため、混在ゾーンだった版で派生が書き足した内容を失わないようにする:
    - 旧版の AGENTS.md で、上の2行にない書き足し（エージェント向けの約束等）: Merge manually。約束は `docs/development-guidelines.md` へ移す
    - 旧版の harness-guide.md の表に足したプロダクトの道具の行: Merge manually。`docs/architecture.md` へ移してから置き換える
    - E1 の「プロダクト固有層」の行の移し先に「エージェント向けの約束は `docs/development-guidelines.md`」を足す（AGENTS.md の冒頭の段落と合わせる）
- **理由**: E1 と同じく、v1.11.0 で E1〜E3 をまとめて出す前提だけに頼らず、E3 の前に同期しても派生の記入欄の中身を失わないようにする
- **却下案**: 移行の行を置かず E3 に任せる — E1 の段3で重要指摘になった状況と同じ
- **更新が要る永続文書**: なし

### 決定11: `test_tech_stack_neutrality.py` は、記入欄と切り替え手順書の検査を削除し、中立の検査を残す

- **決定**:
  - 削除: `test_tech_stack_layer_is_a_neutral_form_with_one_example`、`test_every_fill_in_field_is_found_by_the_checklist_grep`、`test_switch_procedure_has_checklist_and_aws_example`（検査の対象がなくなる）
  - 更新: `test_harness_required_commands_stay_in_the_tech_stack_layer` は新しい見出しの範囲を読む（add-feature 段1がそこを読むため）。`test_aws_appears_only_in_the_switch_procedure` は許可リストを空にする（関数名も実態に合わせる）。モジュールの docstring を直す
  - 残す: devcontainer・postCreate・ruff・設計スキルの注記・architecture テンプレート・process ガイド・.gitignore 例の検査
  - `test_derived_customization.py` の「アプリのテストの置き場」の検査は、読む場所を AGENTS.md へ移す（manifest のテストのディレクトリが規則にすべて書かれているかの整合の検査なので残す）。テンプレートの「`tests/app/` に読み替える」の検査はそのまま残す（新しい参照の文言の検査は足さない）
- **理由**: 中立の既定（特定のクラウドに結びつけない）は配布物の実ファイルの検査で、文言の固定ではない。契約テストの基準（承認・外部書き込み・秘密・ガード・有料自動化）には当たらないが、既存の検査なので残す。新しい文言固定のテストは足さない（H の規則）
- **却下案**: ファイルごと削除する — 中立の既定を守る検査まで失う
- **更新が要る永続文書**: なし

### 決定12: 設定ファイルのコメントは add-feature の節を指す

- **決定**: `.devcontainer/devcontainer.json`・`postCreate.sh`・`pyproject.toml` のコメントは「add-feature 手順の「プロダクトの道具の導入」に従い、使う機能の作業で足す」を指す。`.mcp.json.example` の付録への参照は同じ節を指す文にする。`docs/architecture.md`（雛形）13行のコメントは「AGENTS.md へ反映する」をやめ、「技術スタック」の節のコメントに「プロダクトの技術スタックの正はこの節」を足す
- **理由**: 参照先が消えるため。architecture.md が正であることを、派生が最初に書く場所で示す
- **却下案**: コメントを削除する — 設定を足す時期と手順の手がかりがなくなる
- **更新が要る永続文書**: `docs/architecture.md`（正典では空の雛形のコメントだけ）

### 決定13: S-AC6 は、配布物の一時コピーでの実機操作と文書レビューで確かめる

- **決定**: 段2で、配布物を一時ディレクトリに生成し（origin を GitHub の URL、`git init` 済み）、品質ゲートを流す。配布物の中で、setup-project の手順書 → harness-guide → add-feature の順にたどり、切り替えの作業を求める記述がないことと、「プロダクトの道具の導入」に着くことを確かめる。エージェントに派生を作らせて機能を実装させる実機操作はしない
- **理由**: 変えたのは手順の記述で、流れの確認は記述をたどれば足りる。実際に機能を実装させると、プロダクトの選定が要り、費用に見合わない
- **却下案**: 一時コピーで setup-project と add-feature を対話で実行する — 上の理由
- **更新が要る永続文書**: なし

## 新しい依存

なし

## 実装上の注意

### 既存の派生の移行への申し送り（E3 の材料）

v1.10.0 以前の AGENTS.md を持つ派生（task3b など）が v1.11.0 を取り込むとき、次が要る。

1. **記入欄の中身**: 「プロダクトの技術スタック」は `docs/architecture.md` の技術スタックの節へ、「プロダクトの確認コマンド」は `docs/development-guidelines.md` の「プロダクトの確認コマンド」へ移してから、節を消す。すでに同じ事実があれば移さずに消す（task3b は R1'b で8行）
2. **ゾーンの変化**: AGENTS.md と harness-guide.md は harness（Replace）になる。旧版の記入欄とプロダクト固有層は、derived-customization の移行の行（Merge manually）が優先する。harness-guide.md の表に足したプロダクトの道具の行は、architecture.md にあれば消し、なければ移す
3. **tech-stack-switch.md**: 正典から消える。派生で変えていなければ削除する。`docs/derived-deviations.md` に切り替えの記録（例: チェックリストの読み替え）があれば、その行を消すか、add-feature の「プロダクトの道具の導入」へ読み替える
4. **派生の永続文書に写した規則**: task3b の repository-structure.md（7回）・development-guidelines.md（5回）の「アプリのテストの置き場」の写しは、AGENTS.md の節への参照に置き換えてよい（プロジェクトの文書なので、移行は派生の判断）
5. **記録しない範囲**: 切り替えで行った `pyproject.toml` の `name`・`description`・`include` の変更は、引き続き記録しない（derived-customization の言い換えた行）
6. **旧版のプロダクト固有層にあった、エージェント向けの約束**（例: task3b の「会社の機密・社外秘は扱わない」）: `docs/development-guidelines.md` へ移す（E1 の申し送り1は移し先を PRD などとしていたが、約束は開発の規則なのでこちらに置く）
7. **テスト**: `test_tech_stack_neutrality.py` は配布しない（forbidden_paths）ので影響なし。`test_derived_customization.py` も同じ

### 参照を残す箇所（S-AC4 の例外）

- derived-customization の統合の規則の移行の行: 旧版の AGENTS.md の節名
- derived-project-rollout の Outfit パイロット初期 manifest（232行）: outfit の旧 `CLAUDE.md` の実在の節名
- `.steering/`・`docs/ideas/`: 履歴・構想
- `tests/hooks/`・`tests/lint/` のフィクスチャのステアリング名 `20261206-tech-stack-switch`: 名前を使うだけで、手順書を参照しない
