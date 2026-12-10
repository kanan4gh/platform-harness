# 要求内容

## 概要

AGENTS.md から技術スタックの記入欄2つをなくし、技術スタックの切り替えを独立の作業にしない形（案D）にする。`docs/procedures/tech-stack-switch.md` を廃止し、中身をハーネス側の1か所ずつへ移す。参照している手順書・アダプタ・スキル・設定のコメント・テスト・manifest を追従させる（波1の WP-E2）。

- **関連Issue**: https://github.com/kanan4gh/project-uroboros-neo/issues/64 （技術スタックの切り替え。案D のコメント）、https://github.com/kanan4gh/project-uroboros-neo/issues/68 （提案5）。Refs で参照し、新しい Issue は作らない
- **使用ハーネス**: Claude Code
- **軽量パス**: 非適用

## パス判定（**通常パス・軽量パスのどちらでも必ず記載する**。基準の正は add-feature 手順のステップ4）

- [x] 1. 既存パターンの踏襲のみで、新しいアーキテクチャ要素・新規依存を導入しない
- [ ] 2. 変更対象が3ファイル以下(テスト除く)
- [ ] 3. 対象文書の更新が不要(対象文書の定義と記録例外の条件は、add-feature 手順ステップ4の基準3にある)
- [x] 4. データ形式・API契約の破壊的変更がない

**判定理由**（満たさない項目はその理由、記録例外を使った項目はその内容を書く）:

- 基準1: 満たす。手順書の廃止、節の移動、参照の追従だけで、新しい依存や仕組みは入れない
- 基準2: 満たさない。テストを除いて28ファイル（削除1を含む）:
  - 規範・手順書: `AGENTS.md`、`docs/procedures/tech-stack-switch.md`（削除）、`docs/procedures/add-feature.md`、`docs/procedures/setup-project.md`、`docs/procedures/derived-customization.md`、`docs/procedures/derived-project-rollout.md`、`docs/procedures/distill.md`
  - 文書: `docs/harness-guide.md`、`docs/architecture.md`（雛形のコメント）
  - アダプタ: `.claude/README.md`、`.claude/commands/add-feature.md`、`.claude/commands/setup-project.md`、`.agents/skills/add-feature/SKILL.md`
  - 設計スキル10ファイル: `.claude/skills/architecture-design/guide.md`、`.claude/skills/functional-design/{guide,template}.md`、`.claude/skills/glossary-creation/{guide,template}.md`、`.claude/skills/repository-structure/{guide,template}.md`、`.claude/skills/development-guidelines/{template.md,guides/implementation.md,guides/process.md}`
  - 設定のコメント: `.devcontainer/devcontainer.json`、`.devcontainer/postCreate.sh`、`.mcp.json.example`、`pyproject.toml`
  - manifest: `distribution/template-manifest.json`
  - テスト: `tests/procedures/test_tech_stack_neutrality.py`、`test_derived_customization.py`、`test_derived_project_rollout.py`、`test_distill_procedure.py`
- 基準3: 満たさない。AGENTS.md の層の構成、手順書の廃止、add-feature・setup-project の流れ（方針・手順そのもの）を変える。記録例外には当たらない
- 基準4: 満たす。manifest の形式（schema）は変えず、宣言の値（include_paths・required_paths・zones）を変えるだけ。AGENTS.md の見出しを読むコードは `scripts/` にない（読むのはテストだけで、この作業で更新する）

## G3受け入れの要否判定

- **判定**: 不要
- **理由**: アダプタとスキルで変えるのは本文の手順記述と注記だけで、frontmatter・ファイル名・配置・`.claude/settings.json`・フックは変えない。`.mcp.json.example`（サンプル）と `pyproject.toml` はコメントだけを変える。add-feature ステップ4の「不要」に当たる

## 背景

依頼書（WP-E2、上位 kanan4gh）による。E1 で AGENTS.md からプロダクト固有層をなくした。残るプロジェクトの内容は技術スタックの記入欄2つで、これは `docs/architecture.md` の写しである。派生 task3b の実測（R1'b）では、切り替えの作業に約18分・7.05 ドルかかり、変えたファイルはすべて混在ゾーンだった。チェックリストの時期の不備（src の include、`[build-system]` は切り替えの時点で決められない）も見つかった。

## 対象

- **要求の出どころ**: Issue・依頼書（WP-E2 依頼書、2026-12-10）
- **対象の ID**: なし

## 範囲の差分

- **追加**:
  - プロダクトの確認コマンドの置き場として、development-guidelines のテンプレートに枠を1つ足す（design.md 決定3）
  - AGENTS.md の補足「汎用層を更新したとき」の「汎用層」を、層の名前をなくすのに合わせて直す（決定1）
- **除外**: `pyproject.toml`・`uv.lock` の中身（コメントの参照先だけ直す。L）、`.gitignore`・`README.md`・`docs/derived-deviations.md` の扱い（K）、チェックサムの検査（I）、既存の派生の移行手順の本文（E3）、設計スキルの本文のコード例、`docs/ideas/`、`.steering/` の過去の記録、`tests/hooks/`・`tests/lint/` のフィクスチャのステアリング名 `20261206-tech-stack-switch`
- **今回だけの条件**:
  - **S-AC1**: AGENTS.md に、プロダクトの技術スタックと確認コマンドの記入欄がない。ハーネスの道具・必須コマンドは残り、プロダクトの技術スタックと確認コマンドは永続文書を指すだけになっている
  - **S-AC2**: 技術スタックの切り替えが独立の作業でなくなり、setup-project の後に、プロダクトの道具を初めて使う機能の作業で必要な設定を入れる流れが、手順書の1か所（add-feature 手順）に書かれている
  - **S-AC3**: 「アプリのテストの置き場」の規則が、ハーネス側の1か所（AGENTS.md）にあり、派生の永続文書に写させる記述がない
  - **S-AC4**: 削除・移動した節を参照していた手順書・アダプタ・スキル・設定のコメント・テストが追従している。参照の残りは、移行の規則と履歴（`.steering/`・`docs/ideas/`・Outfit パイロットの記録）を除いて0
  - **S-AC5**: manifest の宣言と配布物が一致し、配布物の生成と配布のテストが通る。AGENTS.md と harness-guide.md のゾーンを移した理由と、配布時の変換との関係が記録されている
  - **S-AC6**: 配布物の一時コピーで、setup-project の後に「切り替え」の作業をせず、最初の機能の作業に入れることを、手順書をたどって確かめている
  - **S-AC7**: 既存の派生の移行で要ることが、申し送りとして記録されている
  - **S-AC8**: 文書の文言を固定するテストを新しく足していない（既存のテストの更新・削除だけ）
  - **S-AC9**: G3 の要否を基準で判定し、理由を記録している
  - **S-AC10**: ローカル品質ゲート（`--steering` 付き）が全緑

## 確認方法

| キー | 確認方法 | 確かめること(条文は書き写さない) |
|---|---|---|
| S-AC1 | 文書レビュー | AGENTS.md の「ハーネスの道具と運用」の構成と、永続文書を指す記述 |
| S-AC2 | 文書レビュー | add-feature 手順の「プロダクトの道具の導入」と、setup-project・harness-guide・AGENTS.md の補足がそこを指すだけであること |
| S-AC3 | 文書レビュー | AGENTS.md の「アプリのテストの置き場」と、repository-structure のテンプレートが指すだけであること |
| S-AC4 | エージェントの実機操作、文書レビュー | `.steering`・`docs/ideas` を除く grep で参照の残りを数える。読む側（add-feature 段1、setup-project、distill、derived 系、設計スキル）の記述が整合すること |
| S-AC5 | 自動テスト、エージェントの実機操作 | `tests/distribution/` と `test_tech_stack_neutrality.py`。配布物を一時ディレクトリに生成し、`tech-stack-switch.md` がなく、ゾーンの宣言どおりであることを観察する。design.md 決定9の記録 |
| S-AC6 | エージェントの実機操作、文書レビュー | 生成した配布物の一時コピーで品質ゲートを流して全緑を観察し、配布物の中の setup-project → add-feature の手順をたどって、切り替えの作業を求める記述がないことを確かめる。段4の文書レビューでも同じ流れを見る |
| S-AC7 | 文書レビュー | design.md「実装上の注意」の申し送りと、derived-customization の移行の行 |
| S-AC8 | エージェントの実機操作 | `git diff main -- tests/` で、追加したテスト関数がないこと |
| S-AC9 | 文書レビュー | 上の「G3受け入れの要否判定」 |
| S-AC10 | 自動テスト | `uv run python3 scripts/local_quality_gate.py --steering 20261210-retire-tech-stack-switch` |
