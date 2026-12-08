# タスクリスト

## 作業状態

- **状態**: complete
- **状態更新日時**: 2026-12-08T09:40:13+09:00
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

| フェーズ | 消化するステップ |
|---|---|
| 実装フェーズ（フェーズ1〜3） | ステップ5 |
| 4段検証 | ステップ6 |
| 振り返りとドキュメント更新 | ステップ7 |
| `complete`遷移・最終品質ゲート・PR | ステップ7終端・ステップ8（手順管理） |

---

## フェーズ1: 選択関数の一本化（実装フェーズ / ステップ5）

- [x] `steering_lint.select_latest_steering` を追加し、単体テストを書く(R2'・paused・複数未完了・状態の欄なし・不正な状態値・従来どおり・example 除外・tasklist なし・0件)
- [x] `find_latest_tasklist` と `resolve_completion_target`(latest)を切り替える
- [x] R2' の再現テストを追加する(lint CLI の `--require-complete` で G1 違反、`steering_state.py finish` の `--steering` なしで active が遷移)

## フェーズ2: フックの切り替え（実装フェーズ / ステップ5）

- [x] フックが `scripts/steering_lint.py` を読み込み、`select_latest_steering` と `find_incomplete_tasks` を使うように変える(独自の正規表現を削除する。fail-open を維持する)
- [x] フックのテストを追加する(R2' で current と /usr/bin/python3 の両方でリマインド、状態の欄なしの古い未完了では出さない、読み込みに失敗したら終了コード0で無出力、`steering_lint.py` の 3.9 構文検査、同じ関数への委譲)

## フェーズ3: 手順書の更新（実装フェーズ / ステップ5）

- [x] `docs/procedures/steering.md` の「最新」の記述を新しい規則に合わせ、complete からの resume では `--steering` を明示することを書く

## フェーズ4: 4段検証（ステップ6）

- [x] 段1: 静的検証
  - [x] `uv run pytest`(670 passed。/usr/bin/python3 の別プロセステストを含む)
  - [x] `uv run ruff check .`(E501 を1件修正して通過)
  - [x] `uv run basedpyright`(0 errors)
- [x] 段2: 実挙動検証(R2' の fixture で、修正後のフック(/usr/bin/python3)・`steering_state.py`・`steering_lint.py` を起動して観察する)
  - 観察(2026-12-08、scratchpad の R2' fixture。修正前の観察はステップ3で実施済み)
    - フック: /usr/bin/python3 で5回起動し、1〜4回目は無出力、5回目にリマインドの JSON を出力した。終了コードはすべて0(修正前は5回とも無出力)
    - `steering_lint.py --require-complete`(latest): `[G1] .steering/20261206-task-mvp/` で終了コード1(修正前は終了コード0)
    - `steering_state.py finish`(`--steering` なし): task-mvp を対象にした(未完了 → 振り返りなし → 補って成功、の順)。tech-stack-switch は変化なし(修正前は「completeからcompleteへは遷移できません」)
    - `.claude/settings.json` は差分なし(`git diff --stat` で確認)
  - 未確認: 実際の Claude Code セッションでのリマインドの注入(試した手段: なし。このセッションのフックは起動元(main のチェックアウト)の修正前のスクリプトが実行されるため、修正後の動作を観察できない。マージ後に人が確認する。PR 本文の「人の確認が必要な項目」に載せる)
- [x] 段3: コードレビューと指摘対応(`Skill('code-review')`、対象 HEAD~1..HEAD。指摘8件)
  - 修正: 読めない tasklist(非 UTF-8 等)が1つあると選択全体が例外で止まる → `_declared_state` で `OSError`・`UnicodeDecodeError` を宣言なしとして扱い、テストを追加した
  - 修正しない(承認済み設計 D1・D4・D6 の副作用。「判断が必要な事項」として報告する): ① 古い paused・放置された active が、新しい complete より優先され、`--steering` なしのゲートが G1 で落ちる ② フックが paused でもリマインドを出す ③ complete からの resume を `--steering` なしで実行すると、ほかの paused が対象になりうる(手順書で明示を必須にしただけで、コードでは強制していない) ④ 未完了どうしは名前で選ぶ(同じ日付の active と paused)
  - 修正しない(意図した設計または依頼書の指示): フックは自分と同じチェックアウトの lint を使う(D3)、全 tasklist を読む性能(正典で22件。数百件で問題になれば状態セクションだけを読むように改める)、この repo に Issue を作らない(依頼書の指示で Refs #62)
- [x] 段4: スペック準拠検証と指摘対応(implementation-validator: 準拠。相違点1件(重大度: 低)= フックは `find_latest_tasklist` を経由して `select_latest_steering` を呼ぶ → design.md に追記した)
  - doc-reviewer は起動しない: 変更した文書は手順書(`docs/procedures/steering.md`)で、AGENTS.md が列挙する永続ドキュメントではないため。文言は段3の差分レビューの対象に含まれる

## フェーズ5: 振り返りとドキュメント更新（ステップ7）

- [x] 永続ドキュメントの更新要否を判断し、必要な更新とレビューを完了(不要: AGENTS.md が列挙する永続ドキュメントに「最新」の選択やフックの内部の記述はない(`docs/*.md` を grep で確認)。手順書 `steering.md` はステップ5で更新し、段3の差分レビューを受けた)
- [x] README類の更新要否を判断し、必要なら更新(`.claude/README.md` のフックの節に、選択を `steering_lint` に委ねることと、`steering_lint.py` にも 3.9 の制約が及ぶことを追記した。`docs/` 外のため review-docs の対象外)
- [x] 実装後の振り返りを記録
- [x] 全テスト通過、lintエラーなし、リリース判断を記録(pytest 671 passed、ruff・basedpyright 0 件。リリースは v1.10.0 にまとめる)

> 上の全チェック完了後、`python3 scripts/steering_state.py --steering 20261208-latest-steering-selection finish --harness "Claude Code"`で`complete`へ遷移する。その後、add-featureステップ8で最終品質ゲートを1回実行する。

---

## 実装後の振り返り

### 実装完了日

2026-12-08

### 計画と実績の差分

**計画と異なった点**:

- 変更ファイルが1つ増えた(`.claude/README.md`)。README類の更新要否の判断(ステップ7)で、フックの「標準ライブラリ・3.9」の制約が `scripts/steering_lint.py` にも及ぶようになったことを追記した。どのパス判定基準を満たさないかは変わらない(通常パスのまま)
- ステップ3(Explore)・ステップ4(Plan)の委譲を省略し、メインが直接調査・設計した。対象の3か所が依頼書で特定済みで、実物の確認(3.9 での import、R2' の再現)が設計の入力として必要だったため
- design.md の文言を1か所補った(フックは `find_latest_tasklist` を経由して `select_latest_steering` を呼ぶ)。段4の指摘による

**新たに必要になったタスク**:

- 読めない tasklist で選択全体が止まらないようにする修正とテスト(段3の指摘)

**技術的理由でスキップしたタスク**:

- 該当なし

### 学んだこと

**技術的な学び**:

- 「最新」を名前で決めると、同じ日付の複数作業で、完了済みのものが作業中のものを隠す。作業状態という正本があるなら、それで選ぶ。状態更新日時は、完了へ遷移した時刻の方が後になりやすいため、作業中の判定には使えない
- フックから scripts の関数を読み込む場合は、フック自身と同じチェックアウトから `spec_from_file_location` で遅延読み込みする。こうすると、版の組・`sys.path` の汚染回避・fail-open を同時に満たせる。読み込まれる側にも 3.9 の制約が及ぶので、静的検査の対象に加える
- 依頼書の推測4(ゲートの latest が active を見逃す)は、修正前のコードで再現して事実と確かめた。推測は、計画の前に実物で確かめると、受け入れ条件を「再現テスト」として書ける

**プロセス上の改善点**:

- worktree 隔離のガードは、ヒアドキュメントの本文に単独の語 `complete` を含む Bash も拒否する。理由の表示は「git の形が複雑」で、原因が分かりにくい。fixture やテストの記述は Write・Edit ツールで書くと避けられる(すり抜けではない)
- `.steering/*` が `.gitignore` で除外されているため、新しいステアリングは `git add -f` が必要である(AGENTS.md の「`.steering/` は Git で追跡する」と食い違う。.gitignore は他の WP の範囲なので、記録にとどめる)
- 手順書(add-feature ステップ0)の「Issue がなければ作成」は、上位の依頼書の「承認なしで GitHub に書き込まない」・別リポジトリの Issue を参照する運用と衝突する。今回は Refs で別リポジトリの Issue を参照した。手順書に、別リポジトリの Issue を使う場合の扱いがない(不備として記録)
- 依頼書の数(同じ日付の最多8、状態の欄なし16)と、実物(最多3、欄なし9、日付付き22)が違った。数え方の違いとみられる

### 次回への改善提案

- 段3で指摘され、承認済みの設計として残した事項を、後続の WP で判断する: 古い paused・放置された active が新しい complete より優先されること、フックが paused でもリマインドを出すこと、complete からの resume で `--steering` の明示をコードで強制するか、未完了どうしの選び方
- add-feature 手順・アダプタで、`finish`・`resume` にも `--steering` を渡すように揃えるかを検討する(今回は範囲外の S2)
- 派生プロジェクトでは、フックと `scripts/steering_lint.py` を組で配布する(片方だけ古いと、フックは fail-open で黙る)

### リリース判断

| 観点 | 評価 |
|---|---|
| ユーザー価値のあるまとまりか | Yes(リマインド・状態遷移・ゲートの対象選択の不具合修正) |
| 未解決の重大バグ | なし(段3の「重要」4件は承認済み設計の副作用として記録し、後続で判断する) |
| 適切なバージョン種別 | PATCH 相当(ただし本 WP 単独ではリリースしない) |

**提案**:

依頼書のとおり、単独ではリリースしない。A2・B・D・H とまとめて v1.10.0 にする。
