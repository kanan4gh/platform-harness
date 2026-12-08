# 設計書

## 実装アプローチ

add-feature 手順のステップ4に、確認方法の4つ目の区分「文書レビュー」と、契約テストの基準を書く（基準の正はここ1か所）。段4のレビュー対象を基準3の対象文書へ広げ、review-docs 手順を手順書などの種別に対応させる。アダプタの写しは、手順書と同じ内容に文を合わせるだけにする（薄型化は G）。

テストは、D3 の5件を削除し、B の6件のうち「文書が配布される／このテストは配布されない」を見る2件を、manifest の宣言（`required_paths`・`forbidden_paths`）へ移して削除する。manifest の宣言は、ビルダーの `load_manifest` と既存の `tests/distribution/test_template_distribution.py` が汎用に検査する。

## 決めること（選択肢と推奨）

### 1. 確認方法の新しい区分

| 案 | 内容 | 評価 |
|---|---|---|
| **A（推奨）** | 4つ目の区分 **「文書レビュー」** を足す | 段3の「コードレビュー」と名前で区別できる。判定の場と実行者を固定できる |
| B | 区分名を「レビュー」にする | 依頼書の例どおりだが、段3のコードレビューと取り違えやすい |
| C | 区分を足さず「人の確認」で扱う | マージ前の人の負担が増え、依頼の方針①に合わない |

**決定（案A）の中身**:

- **使ってよい条件**: 条件の対象が**文書の内容**（基準3の対象文書: AGENTS.md・アダプタの規範記述・スキル・永続ドキュメント・手順書・テンプレート）であり、**契約テストの基準に当たらない**こと。基準に当たる規則は、文書の変更でも「自動テスト」を含める
- **判定する段と実行者**: 段4の文書レビュー（`docs/procedures/review-docs.md`、著者と独立した実行主体。Claude Code では `doc-reviewer`）が、「文書レビュー」とした受け入れ条件ごとに合否を報告する。段3のコードレビューも差分を見るが、合否の判定は段4に置く
- **軽量パス**: 確認方法に「文書レビュー」を含む計画では、軽量パスでも段4の文書レビューを省略しない（軽量パスは段4を省略できるため、判定の場がなくなるのを防ぐ）

### 2. 契約テストにするものの基準

**書く場所（1か所）**: `docs/procedures/add-feature.md` ステップ4の4（確認方法を決める場所）。アダプタ・review-docs は「手順書ステップ4の基準」と参照だけする。

| 案 | 場所 | 評価 |
|---|---|---|
| **A（推奨）** | add-feature.md ステップ4の4 | 確認方法を決めるその場で読まれる。アダプタは参照だけで済む |
| B | `docs/development-guidelines.md` | 作業の途中で読まれる保証がない |
| C | AGENTS.md | 正典が厚くなり、派生への同期対象も増える |

**基準の中身（案）**: 文書の変更でも、次の規則を定める・変える受け入れ条件は「自動テスト」を含める。外れたとき、レビューでの見落としが承認境界の破れや取り消しにくい操作につながるためである。

1. 承認ゲート（承認を求める位置と数、承認なしに先へ進まないこと）
2. 外部への書き込みの承認（GitHub の Issue・PR・push・マージ・リリース等）
3. 秘密情報の扱い
4. ハーネスのガード・権限・フック（ガードが拒否する語をコマンド例に含めない等）
5. 外部自動化ポリシー（従量課金型の非対話 LLM 実行を使わない）

あわせて次を書く:

- 検査は、できるだけ機構（lint・スクリプト・manifest の宣言）で行う
- 上の基準に当たらない文書の変更は「文書レビュー」で確かめ、**文言の有無を固定するテストを新しく足さない**。既存の文言固定テストが文書の変更で落ちた場合は、変更に合わせて更新してよい（整理は別の作業で行う）

### 3. 段4のレビュー対象

| 案 | 対象 | 評価 |
|---|---|---|
| **A（推奨）** | 基準3の対象文書（スキルを含む）を変えた場合 | 「文書レビュー」の判定の場と対象が一致する。WP-B・D の実績（手順書の変更で doc-reviewer を使った）を規則にする |
| B | 今のまま `docs/` の永続ドキュメントだけ | 手順書だけの変更で、文書レビューの判定の場がなくなる |
| C | すべての Markdown | `.steering/` 等まで入り、過剰 |

案Aに合わせ、`docs/procedures/review-docs.md` の手順1の種別に「手順書・テンプレート・アダプタ・スキル等」を足し（種別ごとの追加観点がない種別は5観点で評価）、add-feature の段4から呼ばれたときは「文書レビュー」の受け入れ条件ごとに合否を報告する、と書く。ステップ7の2（ステップ7で `docs/` を更新した場合のレビュー）は変えない。

### 4. 既存の文言固定のテスト（D2 69件など）

上位の見立てどおり、**H では削除しない**。「これ以上増やさない」規則だけを、2の基準と同じ場所に入れる。異なる判断はない。

### 5. B の6件

汎用のパス実在の検査は**作らない**。試しに、手順書・アダプタ・永続ドキュメント（68ファイル）のコードスパンからパスらしい語を拾うと520件あり、33件（約6%）が実在しなかった。すべて正当なもの（`tests/app/` などの派生での例、派生プロジェクトのパス、`.codex/hooks.json` など「ある場合」の任意ファイル、`.claude/worktrees/` など実行時にできるもの）で、除外の一覧を手で保つ必要がある。除外の一覧は、新しい固定の種になる。

| # | テスト | 扱い | 理由 |
|---|---|---|---|
| B1 | `test_derived_customization.py::test_paths_in_the_removal_tables_exist` | (b) 残す | 「外してよい配布物」の表は、実在する配布物を列挙することが意味そのもの。一覧と実態の一致の検査で、文言を固定しない。汎用の検査は上の理由で作らない |
| B2 | `test_derived_customization.py::test_new_documents_are_distributed_and_this_test_is_not` | (a) manifest に寄せて削除 | `docs/derived-deviations.md`・`docs/procedures/derived-customization.md` を `required_paths` へ、`tests/procedures/test_derived_customization.py` を `forbidden_paths` へ入れる。違反は `load_manifest` が拒否し、既存の `test_real_manifest_*` が検出する |
| B3 | `test_guard_forbidden_words.py::test_targets_cover_procedures_and_every_adapter` | (b) 残す | ガード（基準の4）の検査の対象範囲を守る自己検査。対象の glob を狭めると、安全規則の検査が黙って抜ける |
| B4 | `test_skill_norm_alignment.py::test_targets_cover_design_skills_and_every_harness` | (b) 残す | 外部自動化ポリシー・PR の流れ（基準の5）の検査の対象範囲を守る自己検査。理由は B3 と同じ |
| B5 | `test_tech_stack_neutrality.py::test_switch_procedure_is_distributed_and_this_test_is_not` | (a) manifest に寄せて削除 | `docs/procedures/tech-stack-switch.md` を `required_paths` へ、`tests/procedures/test_tech_stack_neutrality.py` を `forbidden_paths` へ入れる。検出は B2 と同じ |
| B6 | `tests/adapters/test_kiro_adapter.py::test_all_kiro_skills_have_valid_metadata_and_procedure_reference` | (b) 残す | スキルの frontmatter（名前・説明の長さ）はスキルの表示と読み込みを決める構造で、G3 の観察対象。手順書への参照は薄いラッパの不変条件。文言の固定ではない |

`forbidden_paths` に入れるのは、正典にだけある（`include_paths` にない）テストであり、配布の内容は変わらない。

### 6. D3 の削除で失われる保証

| 案 | 内容 | 評価 |
|---|---|---|
| **A（推奨）** | 削除だけ | 台帳の**形**（列・一意キー・分類値・行の書式・Remote の一意性）は、残るテスト（`test_catalog_uses_remote_as_unique_key_and_defines_classifications`、`test_every_catalog_row_has_unique_remote_and_required_values` 等）が引き続き守る。**値**（候補・優先度・展開履歴）は、展開手順のフェーズ5の6「別の台帳更新PR」で、マージする人が確かめる |
| B | 展開手順書に「台帳更新PRで、人が値を preflight 記録と照合する」を足す | 該当の行は manifest の変換（配布時の書き換え）の前提文字列であり、触ると変換の修正も要る。範囲に対して費用が大きい |

### 7. 基準3の「対象文書」

| 案 | 内容 | 評価 |
|---|---|---|
| **A（推奨）** | スキルを別の項目として足す: 「各ハーネスの**スキル**（`.claude/skills/` / `.agents/skills/` / `.kiro/skills/`。手順書の薄いラッパと、設計スキルのガイド・テンプレートの両方）」。アダプタの項目は `CLAUDE.md` / `.claude/commands/` 等にする | 設計スキルのテンプレートは、派生の永続ドキュメントの雛形になるため、方針の変更に当たりうることが読み取れる |
| B | アダプタの項目の列挙に `.claude/skills/` を足すだけ | 設計スキルのガイド・テンプレートが入ることが読み取りにくい |

写しである `docs/procedures/validate-implementation.md` の基準3の記述も同じく直す。テンプレート（`docs/procedures/templates/requirements.md`）の同じ一覧は F の範囲のため直さず、不備として記録する。

## 変更するコンポーネント

| ファイル | 変更 |
|---|---|
| `docs/procedures/add-feature.md` | 基準3にスキル / ステップ4の4に「文書レビュー」と契約テストの基準 / 段4の対象 / 軽量パスの縮約に1文 |
| `.claude/commands/add-feature.md` | ステップ4の4の写し / 段4の doc-reviewer の起動条件 / 軽量パスの縮約 |
| `.agents/skills/add-feature/SKILL.md`・`.kiro/skills/add-feature/SKILL.md` | 段4のレビュー条件（「docs/を変更した場合」）を対象文書に合わせる |
| `docs/procedures/review-docs.md` | 種別に手順書等を足す / 段4から呼ばれた場合の「文書レビュー」条件の合否報告 |
| `docs/procedures/validate-implementation.md` | 基準3の写しにスキル |
| `distribution/template-manifest.json` | `required_paths` に3件、`forbidden_paths` に2件 |
| `tests/procedures/test_derived_project_rollout.py` | D3 の5件と補助関数 `outfit_manifest` を削除 |
| `tests/procedures/test_derived_customization.py`・`tests/procedures/test_tech_stack_neutrality.py` | B2・B5 を削除（使われなくなる補助・定数も削除） |

**実装での変更（tasklist.md に理由を記録）**:

- `tests/procedures/test_derived_project_rollout.py` の補助関数 `outfit_manifest` は、残すテストが使うため削除しない
- 段3の指摘で `.claude/README.md`（段4の説明）を対象に加え、`docs/procedures/validate-implementation.md` に、文書レビューの条件の判定の優先を足した
- 手順書から `docs/external-automation-policy.md` へのパスの参照を外し、名前だけにした（外してよい配布物の表の参照元の検査に合わせるため）

## 検証方針

- **自動テスト**: 段1（pytest・ruff・basedpyright）と最終ゲート。件数 685 → 678 を確認する
- **エージェントの実機操作（段2）**: 一時的に manifest を壊し（必須の文書を `include_paths` から外す、正典専用テストを `include_paths` に入れる）、`tests/distribution/test_template_distribution.py` が落ちることを確かめ、元に戻す。`git diff` でテストの差分が削除だけであることを確かめる。この WP の requirements.md が新しい区分で書けていること（手順の定義を実データに1回適用）を観察する
- **文書レビュー（段4）**: `doc-reviewer` に、変更した手順書・アダプタと、requirements.md の「文書レビュー」の受け入れ条件ごとの合否を求める。`implementation-validator` を並列に起動する
- **段3**: `Skill('code-review')`

## 影響範囲の分析

- 既存のテストは、ステップ4に3つの区分の語があること（`test_acceptance_criteria_verification_methods_are_planned_without_a_new_gate`）、基準3の対象文書の冒頭句（`test_criterion3_names_the_documents_it_applies_to`）、段2のスキップは純ドキュメントだけであること等を見ている。区分を足し、冒頭句を保てば落ちない
- テンプレートの確認方法の一覧（3つ）・基準3の一覧が、手順書と食い違う（F で直す）
