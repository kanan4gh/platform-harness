# 要求内容

## 概要

正典の `.gitignore` が `.steering/*` を除外しているため、`AGENTS.md` の「`.steering/` の作業ディレクトリは Git で追跡し、履歴として保持する」と矛盾している。除外をなくして規範と一致させ、それに直接依存する manifest の変換と配布のテストを直す(WP-A2)。

- **関連Issue**: Refs https://github.com/kanan4gh/project-uroboros-neo/issues/63 (別リポジトリの Issue のため Closes ではなく Refs で参照する。新しい Issue は作らない)
- **使用ハーネス**: Claude Code
- **軽量パス**: 非適用

## パス判定（**通常パス・軽量パスのどちらでも必ず記載する**。基準の正は add-feature 手順のステップ4）

- [x] 1. 既存パターンの踏襲のみで、新しいアーキテクチャ要素・新規依存を導入しない
- [ ] 2. 変更対象が3ファイル以下(テスト除く)
- [x] 3. 対象文書の更新が不要
- [x] 4. データ形式・API契約の破壊的変更がない

**判定理由**:

- 基準1: **満たす**。`.gitignore` の行を削除し、manifest の変換を1つ外すだけである。追加するテストも、既存の `tests/lint/test_worktree_scan_exclusion.py` と同じ `git check-ignore --no-index` のパターンを踏襲する
- 基準2: **満たさない(7つのステアリングの扱いが (a) の場合)**。製品の変更は `.gitignore` と `distribution/template-manifest.json` の2ファイルである。(a) を選ぶと、7つのステアリング(合計19ファイル)を追跡に入れるため、3ファイルを超える。(b)・(c) なら2ファイルで満たす
- 基準3: **満たす**。`AGENTS.md` 119行は既に「追跡する」と定めており、今回はそれに設定を合わせるだけである。手順書・アダプタに `git add -f` の記述や前提はない(下の「背景」を参照)ため、更新しない
- 基準4: **満たす**。manifest の形式(schema)は変えず、変換の項目を1つ減らすだけである。配布物の `.gitignore` は、v1.9.0 の配布物と比べて空行が1行減る見込み(design.md「決めること2」)。ignore の規則は同じである

結論: **通常パス**。基準2は (a) を選ぶと満たさない。また、依頼書が「方針の選択肢を design.md で示す」ことを求めており、`.gitignore` の形と7つのステアリングの扱いに設計判断がある。軽量パスの前提(設計判断が発生しないこと)に合わないため、(b)・(c) の場合でも通常パスとする。

## G3受け入れの判定

**不要**と判定する。

- 変えるのは `.gitignore`、`distribution/template-manifest.json`、テスト、ステアリングの記録である。スキル・エージェント・コマンドの定義メタデータ、`.claude/settings.json` 等の権限・フック・承認ポリシー、フックの定義・登録は変えない
- 判定の軸(G3 が観察する表示と実読込、承認境界、Stop 挙動)のどれも変わらない。`.gitignore` は G3 の観察対象ではなく、手順書の「要」の列挙にもない

## 背景

- 正典の `.gitignore`(12〜15行)は `.steering/*` と `!.steering/example/` で、日付付きのステアリングを除外している。`AGENTS.md` 119行と矛盾し、追跡には `git add -f` が要る。手順書には書かれておらず、B-2 以降のセッション(A1 を含む)は `git add -f` で回避してきた
- この行は 2026-06-27 のコミット `041770e`(ステアリング `20260627-gitignore-steering`、Issue kanan4gh/platform-harness#4)で入った。理由は「テンプレートとして複製したときに、過去の作業記録が引き継がれないようにする」ことだった。v1.8.0 から、配布物は `distribution/template-manifest.json` の許可リストで作られ、`.steering/` は `example/` だけが配布される。**元の理由は、別の仕組みで解決済み**である
- 配布では、manifest の変換(`transformations` の1つ目、`.gitignore` の `replace_exact_once`)がこのブロックを消しているため、派生プロジェクトでは矛盾は起きていない。問題は正典だけである
- 実害: U6(PR #69)のステアリング `20261126-setup-project-operating-rules` は、正典の `main` にも起動元のチェックアウトのディスクにもない(本作業で確認。2026-12-08)。また、起動元のチェックアウトには、ディスクにだけあり git に入っていないステアリングが7つある(下の「調査結果」)
- 手順書とアダプタの `git add -f`: `AGENTS.md`、`CLAUDE.md`、`docs/`、`.claude/`、`.agents/`、`.kiro/`、`.codex/`、`scripts/` を検索し、`git add -f`・`add --force` の記述や前提はなかった。手順書 `docs/procedures/template-distribution.md` の検証項目6(新しい日付付きステアリングが通常の `git add -A` で index に入る)は、配布物側の契約で、今回の変更と整合する
- A1 の実セッションでの確認(リマインドの注入)は、PR #75 のマージ後に済んだ(上位が確認。A1 のステアリングの「未確認」の行は、記録だけの PR で直さない代わりに、ここに記録する)

### 調査結果: ローカルにだけある7つのステアリング(起動元のチェックアウト、読み取りのみ)

| ステアリング | ファイル | 行数 | 関連Issue | 状態 |
|---|---|---|---|---|
| `20260627-gitignore-steering` | requirements / design / tasklist | 145 | platform-harness#4 | 状態の欄なし、未完了0 |
| `20260715-platform-zero-paid-kiro` | 上記 + acceptance-record | 823 | platform-harness#14 | 状態の欄なし、未完了0 |
| `20260724-approval-gate-hook-failopen` | requirements / design / tasklist | 242 | platform-harness#28 | 状態の欄なし、未完了0 |
| `20260724-impl-verification-notes` | requirements / tasklist | 113 | platform-harness#30 | 状態の欄なし、未完了0 |
| `20260724-ledger-outfit-v1-4-0` | requirements / tasklist | 106 | platform-harness#32 | 状態の欄なし、未完了0 |
| `20260724-lightweight-steering-path` | requirements / design / tasklist | 259 | platform-harness#24 | 状態の欄なし、未完了0 |
| `20260724-tasklist-c3-circularity` | requirements / tasklist | 121 | platform-harness#26 | 状態の欄なし、未完了0 |

- 合計19ファイル、1,809行(計画の提示と承認の質問では「20ファイル」と書いたが、足し算の誤りで、正しくは19。コピー時に確認)。すべて完了済みの旧形式(状態の欄なし、未完了0)である
- 秘密情報・個人情報の検査(API キー、トークン、パスワード、秘密鍵、メールアドレス、ユーザー名・ホームのパス等のパターン): 一致は1件だけである。`20260715-platform-zero-paid-kiro/acceptance-record.md` 53行の、G3 の境界確認で使ったパス `/Users/<ユーザー名>/codex-outside-workspace-smoke.txt` である。同じホームのパスは、追跡済みの `docs/derived-projects.md`、`docs/procedures/derived-project-rollout.md`、`tests/procedures/test_derived_project_rollout.py` に既にある
- lint: worktree の `.steering/` に7つを足した使い捨てのコピー(31ディレクトリ)で、`python3 scripts/steering_lint.py` は終了コード0

## ユースケースの軸

開発者とエージェントが、新しく作った日付付きのステアリングを `git add -f` なしの通常の `git add` で追跡でき、作業履歴を取りこぼさない。

## 実装対象の機能

### 1. 正典の `.gitignore` から `.steering/` の除外をなくす
- 承認された形(design.md「決めること1」)で、3行のブロックを `.gitignore` から消す
- 日付付きのステアリングが、通常の `git add` で追跡に入る

### 2. manifest の変換を外す
- `distribution/template-manifest.json` の `transformations` から、`.gitignore` の `replace_exact_once` を1つだけ削除する。ほかの manifest の変更はしない(WP-B が後で触るため)
- 配布物の `.gitignore` が、v1.9.0 の配布物と一致する(違うなら違いと理由を記録する)

### 3. 配布のテストの更新とテストの追加
- `tests/distribution/test_template_distribution.py` の合成フィクスチャ(`STEERING_IGNORE_BLOCK`)を、正典の現状に合わせて直す(design.md「決めること5」)
- 正典の `.gitignore` が日付付きのステアリングを無視しないことを、`git check-ignore` の振る舞いで確かめるテストを足す

### 4. ローカルにだけある7つのステアリング
- 承認された扱い(design.md「決めること3」)のとおりにする

## 受け入れ条件

### `.gitignore` と追跡
- [ ] 正典の `.gitignore` が `.steering/` を除外せず、新しく作った日付付きのステアリングが通常の `git add` で追跡に入る(確認方法: 自動テスト(`git check-ignore --no-index`) / エージェントの実機操作(本ステアリング自体を `-f` なしの `git add` で追加し、`git ls-files` で確かめる))

### 配布
- [ ] 配布物の生成が成功し、配布物の `.gitignore` の内容が v1.9.0 の配布物と一致する。違う場合は違いと理由を記録する(確認方法: エージェントの実機操作(使い捨てのクローンで、本ブランチのコミットに一時タグを付けて生成し、v1.9.0 から生成したものと比べる))
- [ ] 配布のテストが通る(確認方法: 自動テスト)

### 7つのステアリング
- [ ] 7つのステアリングが、承認された扱いのとおりになっている(確認方法: エージェントの実機操作(`git ls-files` と起動元との内容の一致、lint))

### 方針
- [ ] 文書の文言を固定するテストを新しく足していない(確認方法: エージェントの実機操作(追加・変更したテストの差分を、段3で確かめる))
- [ ] G3 の要否を手順の基準で判定し、理由を記録している(確認方法: エージェントの実機操作(本ファイルの「G3受け入れの判定」))
- [ ] ローカル品質ゲートが全緑(`--steering 20261208-track-steering-dirs`)(確認方法: 自動テスト)

## 成功指標

- 正典で `git add -f` が不要になる
- 配布物の ignore の規則は v1.9.0 と同じまま

## スコープ外

- ゾーンの宣言(WP-B)、`AGENTS.md` の構成(WP-E1)、変換の削除以外の manifest の変更
- `.claude/settings.json`、リリース(後で v1.10.0 にまとめる)
- A1 のステアリングの「未確認」の行の修正(上の「背景」に記録した)
- 失われた U6 のステアリング `20261126-setup-project-operating-rules` の復元(どこにも残っていないため)
- `docs/derived-projects.md` の、派生プロジェクトの `.gitignore` に関する記述(台帳の記録で、今回の変更では値が変わらない)

## 参照ドキュメント

- `AGENTS.md` 119行 - `.steering/` の追跡の規範
- `docs/procedures/add-feature.md` - パス判定・G3 判定
- `docs/procedures/template-distribution.md` - 配布物の生成と検証
- `.steering/20260627-gitignore-steering/`(起動元のチェックアウトのみ) - 除外を入れたときの記録
