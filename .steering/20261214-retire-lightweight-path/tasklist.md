# タスクリスト

## 作業状態

- **状態**: active
- **状態更新日時**: 2026-12-14T05:58:00+09:00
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

## 計測

- **開始**: 2026-12-14 05:54(JST)
- **終了**: (ステップ8で記録)

---

## フェーズ1: lint とテスト（実装フェーズ / ステップ5）

- [x] `tests/lint/test_steering_lint.py`: 軽量パスの2つのテストを、決定1の規則のテストに置き換える(先に書き、今の lint で落ちることを確かめる)。requirements.md は旧い形(宣言行・パス判定・使用ハーネス・G3 の節あり)と新しい形(決定9〜11の後)の両方を使う
  - 変更前の lint で3件が落ちた(完了済みの新しい形、作業中の旧い形、完了検査の対象の旧い形)。変更後は通る
- [x] `scripts/steering_lint.py`: `LIGHTWEIGHT_PATTERN`・`has_lightweight_declaration` を消し、C1 を決定1の規則にする(docstring の C1 の説明も)
- [x] 正典の `.steering/` 全体で `python3 scripts/steering_lint.py` を実行し、design.md のない8件が通ることを確かめる
  - 結果: 通常 lint は違反0(design.md のない8件を含む)。`--require-complete`(latest)は、この作業が active のため G1 だけ(想定どおり)
- [x] `tests/procedures/test_lightweight_path_criteria.py` を消す

## フェーズ2: 手順書とテンプレート（実装フェーズ / ステップ5）

- [x] `docs/procedures/add-feature.md`: ステップ4を決定3の順に組み直す(パス判定の削除、G3を項目2へ、対象文書を項目3へ)。項目4(確認方法)・項目5(ステアリングの作成)から軽量パスの記述を消す
  - [x] 項目2(G3)の記録の規則に「『不要』なら理由を1行で書く」を足す(決定11)
    - 実装中の変更: 1行の規則は steering 手順の「requirements.md の書き方」に書き、add-feature の項目2はそこを参照する形にした。決定9(書き方は1か所)と重ならないようにするため。design.md の決定11に追記した
  - [x] 項目4の「書き方はテンプレートの『対象』の注記」と、項目5の「テンプレートの冒頭の注記」を、steering 手順の小節「requirements.md の書き方」への参照に直す(決定9)
- [x] `docs/procedures/add-feature.md`: ステップ4.5(提示から パス判定を消す。変更対象ファイルは tasklist.md から。決定7)、ステップ5(エスカレーション)、ステップ6(縮約 → 決定5の1文。段4の「基準3」)、ステップ7(「基準3」)、「プロダクトの道具の導入」の注記、完了条件
- [x] `docs/procedures/validate-implementation.md`: 決定4。「差分形式(テンプレート `docs/procedures/templates/`)」を steering 手順の小節への参照に直す(決定9)
- [x] `docs/procedures/steering.md`: モード1の項目4・5(パス判定と使用ハーネスを外す)
  - [x] モード1に小節「requirements.md の書き方」を作り、テンプレートから外す説明(差分形式、PRD の参照の固定、PRD の ID がない場合の `S-AC`、確認方法の表、G3 の1行の形)をまとめる(決定9・11)
  - [x] 再開の「requirements の使用ハーネス欄へ必要な追記」を消す(決定10)
- [x] `docs/procedures/review-docs.md`: 「基準3の対象文書」の言い換え
- [x] `docs/procedures/derived-customization.md`: 「軽量パス基準3の対象文書」の言い換え
- [x] `docs/procedures/templates/requirements.md`: 決定2(パス判定と宣言行を消す)、決定9(説明を外して記入欄だけにする)、決定10(使用ハーネスを外す)、決定11(G3 を1項目に)
- [x] `.steering/example/requirements.md`: 決定2・10・11に合わせる(記入例の冒頭の「これは記入例である」の注記は、記入例の説明なので残す)
- [x] `AGENTS.md`: ステアリングの作成規則(ファイル構成とパス判定の段落)、`docs/` 直下の文書の注記、`.steering/` の design.md の説明、併用規約のファイル数、併用規約の使用ハーネスの記録先を tasklist にする(決定10)

## フェーズ3: アダプタ（実装フェーズ / ステップ5）

- [x] `.claude/commands/add-feature.md`: ステップ1の3、ステップ4の2〜5、ステップ4.5、ステップ5のエスカレーション、ステップ6の縮約と段4、ステップ7の3、完了条件(手順書に合わせ、手順書の事実を写さない)
- [x] `.claude/README.md`: ファイル構成の2か所と、段4の doc-reviewer の起動条件
- [x] `.agents/skills/add-feature/SKILL.md`・`.kiro/skills/add-feature/SKILL.md`: 「基準3の対象文書」の言い換え
- [x] `.kiro/agents/implementation-validator.md`: 軽量パスの読み替えの文を消す
- [x] `.agents/skills/steering/SKILL.md`・`.kiro/skills/steering/SKILL.md`: 再開時の「requirements.md の使用ハーネス欄に追記」を消す(決定10)
  - [x] `tests/adapters/test_kiro_adapter.py` の「使用ハーネス欄」の検査を、手順の変更に合わせて更新する(既存のテストの更新。新しい文言の検査は足さない)
    - 別の文言に差し替えると、文言の固定を付け替えることになる。そのため、該当の assert 1行を消した。同じテストの「再開依頼」の検査は残る
- [x] 残りの確認: `git grep -n -E "軽量パス|通常パス|パス判定|記録例外|基準[1-4]"` と `git grep -n "使用ハーネス"` を、日付付きの `.steering/` と `docs/ideas/` を除いて実行し、残すものを下の「残すもの」に理由とともに書く

## フェーズ4: 4段検証（ステップ6）

- [x] 段1: 静的検証
  - [x] `uv run pytest`(692 passed)
  - [x] `uv run ruff check .`(All checks passed)
  - [x] `uv run basedpyright`(0 errors)
  - [x] テストの件数の変化と、消した行数(手順書・アダプタ・lint・テストごと)を記録する
    - テストの件数: main 701 → 692(-9)。`test_lightweight_path_criteria.py` の11件を削除し、`test_steering_lint.py` は61 → 63件(軽量パスの4件を消し、C1 の3テスト×旧い形と新しい形の6件を足した)
    - 行数(main との差分、追加/削除): 手順書・テンプレート・正典 +63/-106(add-feature 24/46、steering 18/4、templates/requirements 10/39、validate-implementation 4/10、AGENTS 5/5、review-docs 1/1、derived-customization 1/1)。アダプタ +25/-34(.claude/commands/add-feature 17/26、.claude/README 3/3、Codex・Kiro のスキルと Kiro のエージェント 各1/1)。lint +26/-15。テスト +67/-171(test_steering_lint 67/18、test_kiro_adapter 0/1、test_lightweight_path_criteria 0/152)。記入例 `.steering/example/requirements.md` は別に数える
- [x] 段2: 実挙動検証(正典の `.steering/` で lint を実行する。一時コピーの宣言つきステアリングを active に戻して C1 を観察する。変換の後の配布物を生成し、消したテストへの参照と軽量パスの記述が残らないことを観察する)
  - 正典(作業ツリー)の `.steering/` 全体: 通常 lint は違反0。design.md のない8件を含む
  - 一時コピー(scratchpad)で `20260725-worktree-gitignore`(宣言あり・design.md なし)を観察した: 通常 lint では違反0。`--require-complete 20260725-worktree-gitignore` で明示すると C1(決定1のとおり。完了検査の対象には design.md を求める)。タスクを1つ未完了に戻すと C1 と C3(旧形式の tasklist に状態がない)
  - 配布物: 一時コピーにタグを付けて `build_template_distribution.py` で生成した。`test_lightweight_path_criteria` への参照はない。軽量パスの語の残りは「残すもの」の3つと同じ。テンプレートは正典と同一。配布物の pytest は、git リポジトリの外では `git check-ignore` を使う4件が環境の理由で落ち、`git init` した中では339件すべて通った。配布物の steering lint は違反0
- [ ] 段3: コードレビューと指摘対応
- [ ] 段4: スペック準拠検証と指摘対応(implementation-validator と doc-reviewer)

## フェーズ5: 振り返りとドキュメント更新（ステップ7）

- [ ] 永続ドキュメントの更新要否を判断し、必要な更新とレビューを完了
- [ ] README類の更新要否を判断し、必要なら更新
- [ ] 派生への影響(リリースノートの材料)を下の節にまとめる
- [ ] 実装後の振り返りを記録
- [ ] 全テスト通過、lintエラーなし、リリース判断を記録

> 上の全チェック完了後、`python3 scripts/steering_state.py finish --harness "Claude Code"`で`complete`へ遷移する。その後、add-featureステップ8で最終品質ゲートを1回実行する。

---

## 残すもの

`git grep -n -E "軽量パス|通常パス|パス判定|記録例外|基準[1-4]"`(日付付きの `.steering/` と `docs/ideas/` を除く)の残りは次の3つで、どれも理由があって残す。

| 場所 | 理由 |
|---|---|
| `.claude/agents/implementation-validator.md` の frontmatter の `description` | frontmatter は範囲外。変えると G3 が要る(add-feature ステップ4の2)。本文は手順書を参照するだけで、軽量パスの記述はない。次に frontmatter を変える作業(G3 を行う作業)で直す |
| `scripts/steering_lint.py` の `check_required_files` の docstring | 完了済みの履歴で design.md の欠落を許す理由(廃止した軽量パスのステアリングを読めるようにする)の説明 |
| `tests/lint/test_steering_lint.py` の `OLD_FORM_REQUIREMENTS` | 廃止より前の形の requirements.md を通すことを確かめるための入力(S-AC2) |

`git grep -n "使用ハーネス"`(同じ範囲、`tests/`・`scripts/` を除く)の残りは、tasklist の作業状態・中断記録・状態遷移・G3の受け入れ記録に関するものだけである。requirements.md に使用ハーネスを書く手順は残っていない。

## 派生への影響

(ステップ7で記録する)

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
