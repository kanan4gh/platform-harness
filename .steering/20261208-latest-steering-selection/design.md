# 設計書

## アーキテクチャ概要

「最新のステアリング」を決める事実を、`scripts/steering_lint.py` の `select_latest_steering` の1か所に置き、3つの利用箇所がこれを呼ぶ。

```
scripts/steering_lint.py
  select_latest_steering(project_root) -> Path | None   ← 唯一の定義
    ├─ find_latest_tasklist()          ← steering_state.resolve_tasklist(--steering なし)
    ├─ resolve_completion_target("latest") ← local_quality_gate(--steering なし)→ steering_lint --require-complete
    └─ (importlib で読み込み)
       .claude/hooks/remind_tasklist_update.py has_active_steering_work()
```

## 決めること（選択肢と推奨）

### D1. 「最新」の定義

| 案 | 内容 | 評価 |
|---|---|---|
| **(a) 状態で選ぶ(推奨)** | `active`・`paused` と宣言された tasklist を優先し、複数なら名前の最大。なければ名前の最大 | R2' を直せる。日付の境目をまたいだ場合も直せる(下の補足)。状態はすでに tasklist の正本にある |
| (a2) 同じ日付の中だけ状態で選ぶ | 名前の最大の日付のディレクトリの中で、(a)を適用する | 日付ごとに1つなら、従来と完全に同じ。ただし、前日に作った active が、翌日の complete の陰に隠れる(R2' と同じ不具合が日付をまたいで残る) |
| (b) 「状態更新日時」で選ぶ | 記録された日時の最大 | **R2' を直せない**。complete へ遷移した時刻は、active を作った時刻より後になりやすい。状態の欄がない古いものは日時がない |
| (c) 既定をなくす | `--steering` を必須にする | フックは引数を受け取れないので、フックには使えない。派生プロジェクトのスクリプトとの互換性も壊す |
| (d) 命名に時刻を足す | `YYYYMMDDHHMM-` 等 | 既存のディレクトリ・lint・テンプレート・手順書に影響が広い。complete と active の取り違えは、作成の順でも解けない(先に作ったものが後まで続く) |

**推奨: (a)**。tasklist の状態は、steering 手順が「進捗と作業状態の正本」と定めている。これを使えば、名前や時刻の偶然に左右されない。

**補足(挙動の変わる範囲)**: (a) では、日付ごとに1つの場合でも、「古い日付に active・paused があり、新しい日付が complete」のときは、選ばれる対象が古い方に変わる。これは R2' と同じ不具合が、日付をまたいで起きているもので、意図した修正である。既存のテストに、この状況を前提にしたものはない(実装時に全テストで確かめる)。

### D2. 状態の欄がない古いステアリングの扱い

| 案 | 内容 | 評価 |
|---|---|---|
| **(U1) 優先の対象にしない(推奨)** | 優先するのは、`active`・`paused` と明示宣言されたものだけ。宣言がないものは、未完了の行があっても優先しない。ほかに候補がなければ、従来どおり名前の最大が対象になる | 古い未チェック行が、明示的に complete な新しいものや active なものを押しのけることがない。単独の場合は従来と同じ(既存のフックのテストは、状態の欄なし・未完了ありでリマインドを期待しており、これも維持される) |
| (U2) 未完了があれば、未完了として扱う | `effective_state` が complete 相当にならないものを優先する | 古い未チェックの行で、誤ったリマインドや誤った対象選択が起きる(依頼書の懸念そのもの) |

**推奨: U1**。状態の欄がなく未完了がある tasklist は、通常の lint がすでに C3 違反にしている。選択の規則で救う必要はない。状態の値が不正(`状態更新日時` の欠落等)でも、`active`・`paused` と書いてあれば優先する。宣言の意図ははっきりしており、不正自体は通常の lint が C3 で報告するためである。

### D3. 3つの箇所で同じ関数を使うか

**使う(推奨)**。フックの読み込み方は次のとおりである。

- 読み込むのは、**フック自身と同じチェックアウト**の `scripts/steering_lint.py`(`Path(__file__).resolve().parents[2] / "scripts"`)。編集対象の worktree 側ではない。フックとlintの版が、常に組になるためである。依頼書のとおり、Claude Code は起動元のフックを実行する
- `importlib.util.spec_from_file_location` で読み込む。`sys.path` は変えない(同名モジュールとの衝突を避けるため)
- 読み込みは、`main()` の try の中で、最初に必要になったときに行う。モジュールの最上位では行わない。読み込みに失敗したら、リマインドを出さない(fail-open)
- 実物で確認した事実: `/usr/bin/python3`(3.9.6)で、`scripts/steering_lint.py` を import できる(2026-12-08)。依存は標準ライブラリだけで、構文も 3.9 で通る。今後もこの状態を保つため、`steering_lint.py` を 3.9 の構文の検査(既存の `test_hook_scripts_are_loadable_on_python39` と同じ方法)の対象に加える

まとめない案(フックに同じ規則を複製する)は採らない。1つの事実を2か所に置くと、今回の不具合と同じ、ずれの種になるためである。代わりに、「フックの動作が `scripts/steering_lint.py` の存在に依存する」という制約が新しく生まれる。ハーネスの道具として固定で配布されるファイルなので、許容する。

### D4. フックが見る範囲

**「選択された1つ」を見る(推奨)**。(a) の規則では、`active`・`paused` があれば必ずそれが選ばれる。そのため、「active のものすべて」を見る案と、リマインドを出すかどうかの結果は同じになる。選択された1つにすれば、ほかの2つの箇所と同じ関数で説明できる。

- リマインドを出す条件: 選択された対象の tasklist に未完了がある。未完了の判定も `steering_lint.find_incomplete_tasks` を使う(フック独自の正規表現は削除する)
- paused も対象にする。意図的に中断したあとに実装を編集しているなら、tasklist の更新か resume を促すのが妥当なためである

### D5. ゲートの latest(完了検査の対象)

**`select_latest_steering` に従う(推奨)**。`active`・`paused` が1つでもあれば、それが対象になり、G1 で失敗する。依頼書の推測4(active の未完了を見逃して通る)は、これで塞がる。

- 影響: `--steering` なしでゲートを実行すると、関係のない古い paused があっても失敗する。完了検査として安全側の動きであり、add-feature は常に `--steering` を明示するので、通常の運用には影響しない

### D6. 手順書で `--steering` の明示を求めるか

| 案 | 内容 |
|---|---|
| **(S1) complete からの resume だけ明示を求める(推奨)** | `steering.md` に、省略時の選び方を書く。最終ゲートの失敗後の resume(complete → active)では、`--steering` を必須とする。未完了がない状態では、省略時の規則が対象を特定できないためである |
| (S2) finish・pause・resume すべてで明示を求める | add-feature.md、`.claude/commands/add-feature.md`、Codex・Kiro のラッパの記述まで変わる。アダプタの構成は他の WP の範囲であり、(a) の下では finish・pause の省略時の選択は正しくなるので、今回は見送る |

## コンポーネント設計

### 1. `scripts/steering_lint.py`

- `UNFINISHED_STATES = frozenset({"active", "paused"})` を追加する
- `select_latest_steering(project_root) -> Path | None` を追加する。`iter_steering_dirs`(名前の昇順)のうち、tasklist の `parse_task_state(text).value` が `UNFINISHED_STATES` に入るものの最後を返す。なければ最後のディレクトリを返す。0件なら `None` を返す
- `find_latest_tasklist` と `resolve_completion_target` の latest の分岐は、`select_latest_steering` を使う
- Python 3.9 の構文を保つ(フックから読み込まれるため)。モジュールの docstring に、この制約を書く

### 2. `.claude/hooks/remind_tasklist_update.py`

- `has_active_steering_work` は、`steering_lint` を読み込み、`select_latest_steering` で選んだ対象の tasklist に、`find_incomplete_tasks` で未完了があるかを返す(実装では、`select_latest_steering` に委ねる `find_latest_tasklist` を呼ぶ。選ばれたディレクトリに tasklist がなければ、リマインドを出さない)
- 独自の `STEERING_DIR_PATTERN` と `INCOMPLETE_PATTERN` は削除する
- 読み込みに失敗したら例外を投げ、`main()` の fail-open が吸収する。`check()` を直接呼ぶテストのために、読み込みは1回だけキャッシュする

### 3. `docs/procedures/steering.md`

- 規律の担保の「対象を省略(最新)」と「既定では最新」に、最新の定義への参照を足す
- モード1の末尾「最新対象の選択は…名前順で行い」を、新しい規則に置き換える(定義の正は `select_latest_steering`)
- 状態操作の「再開」に、complete からの resume では `--steering` を明示することを足す

## テスト戦略

- `tests/lint/test_steering_lint.py`: `select_latest_steering` の単体テスト。次を確かめる
  - R2'(同じ日付の complete と active)
  - paused の優先
  - 複数の未完了では名前の最大
  - 状態の欄なしで未完了ありは優先しない
  - 状態の値が不正でも active の宣言は優先する
  - 未完了がなければ名前の最大(従来どおり)
  - `example/` の除外
  - tasklist がないディレクトリ
  - 0件
  - `resolve_completion_target("latest")` と CLI(`--require-complete`)が R2' で G1 違反を出す
- `tests/lint/test_steering_state.py`: R2' で、`--steering` なしの `finish` が active の方を遷移させ、complete の方を変えない
- `tests/hooks/test_remind_tasklist_update.py`:
  - R2' で5回目にリマインドを出す。別プロセスで、current と /usr/bin/python3 の両方を使う
  - 状態の欄がない古い未完了と、新しい complete では出さない
  - `steering_lint` を読み込めない場合(フックを、scripts のない場所へ複製して起動)は、終了コード0で何も出さない
  - `steering_lint.py` が 3.9 の構文で解析でき、future import を持つ
  - フックの選択が `steering_lint.select_latest_steering` に委ねられている(同じ関数を呼ぶ)
- 文書の文言を固定するテストは足さない(依頼書の方針)

## 互換性

- CLI の引数と tasklist の形式は変わらない
- `--steering` 省略時の対象が変わるのは、「より大きい名前の complete・状態の欄なしの陰に、`active`・`paused` がある」場合だけである。それ以外は従来と同じ
- 派生プロジェクトは、次のリリース(v1.10.0)で取り込む。フックと `scripts/steering_lint.py` は、組で配布される必要がある(片方だけ古いと、フックは fail-open で黙る)

## 実装の順序

1. `steering_lint.select_latest_steering` とテスト
2. `find_latest_tasklist`・`resolve_completion_target` の切り替えと、`steering_state`・lint CLI の R2' テスト
3. フックの切り替えとテスト(3.9 の別プロセスを含む)
4. `steering.md` の更新
