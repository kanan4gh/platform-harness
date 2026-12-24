# 設計書

> [design.md の書き方](../../docs/procedures/steering.md#designmd-の書き方)

文案は使い捨ての複製に当てて試した（「試行の結果」）。差分の全文は `/private/tmp/harness-reports/wp-q6/draft.diff` にある。

## 決定事項

### 決定1: 残す・外すの判定（A）

基準は「派生が変えるファイルを見るか」である。上位の案と判定は同じになった。

| ファイル | 判定 | 見ているもの |
|---|---|---|
| `scripts/tests/` の5ファイル（README とテスト4つ） | 外す | 合成した入力だけ。道具はハーネスゾーン |
| `tests/lint/test_tool_contracts.py` | 外す | `scripts/` のゲートの項目と `docs/procedures/templates/tasklist.md`。どちらも派生では変えない前提で、変えれば同一性の検査が落ちる |
| `tests/lint/test_type_check_scope.py` | 残す | `pyproject.toml`（混在ゾーン） |
| `tests/lint/test_tool_output_ignored.py`、`test_worktree_scan_exclusion.py` | 残す | `.gitignore`（プロジェクトゾーン）と `.claude/.gitignore` |
| `tests/adapters/test_stop_hook_absence.py` | 残す | `.claude/settings.json`。派生が権限などを変えて差分に記録すると、同一性の検査から外れる。派生が足しうる `.codex/hooks.json` も見る |
| `tests/procedures/test_guard_forbidden_words.py` | 残す | `README.md` と `docs/` 直下など、派生が書く文書 |
| `tests/automation/test_workflow_structure.py` | 残す | ワークフロー。派生が外せるファイルで、旧名の残りも見る。同期 CLI がこのパスを使う（`WORKFLOW_TEST`） |

`test_worktree_scan_exclusion.py:21` に `scripts/tests/test_steering_lint.py` を含むパスがあるが、除外の判定に渡す例の文字列で、実物は読まない。テストの中身は変えないので、そのままにする。

### 決定2: 再び配られないようにする宣言（A）

- **決定**: `forbidden_prefixes` に `scripts/tests/`、`forbidden_paths` に `tests/lint/test_tool_contracts.py` を足す
- **理由**: フォルダーごとなら、後で道具のテストを足しても漏れない。一覧に戻すと生成が失敗することを両方で確かめた
- **注意**: `forbidden_paths` の `scripts/tests/test_template_distribution.py` は重なるが残す。`tests/distribution/test_template_manifest.py:40` が確かめている
- **却下案**: 全部を `forbidden_paths` に書く（テストを足すたびに宣言が要る）

### 決定3: `AGENTS.md` の案内は正典の文のまま残し、配布のときに消す（B）

- **決定**: 正典の `AGENTS.md` は変えない。`template-manifest.json` の `transformations` に、その1文を空へ置き換える項目を足す
- **理由**: 道具を変えるエージェントが必ず読む場所に案内が残り、派生には何も残らない。既にある仕組みで、配布の道具は変えない。正典の文が変わると生成が止まるので、消し忘れに気づく
- **却下案**: `README.md` へ移す（エージェントが必ず読む文書ではなく、気づかれない）。「正典だけ」と書いて残す（派生が毎回読む）

### 決定4: 移行の節を、配布の終了への移行に書き替える（B）

````markdown
### 道具のテストの配布終了への移行

道具の単体テスト（`scripts/tests/`。以前の置き場は`tests/hooks/`・`tests/lint/`・`tests/scripts/`）と`tests/lint/test_tool_contracts.py`は配布から外れた。派生が変えても外してもいなければ、同期 CLI が消すため、テストについてすることはない。

- 変えていた、または外していた場合: 配布版（削除）を選び、`docs/derived-deviations.md`から消えたテストの行を消す。派生に要る確認は`tests/app/`へ移す。
- 派生の文書や手動のワークフローに`uv run pytest scripts/tests`があれば消す。残すと、対象がなく失敗する。なくなったフォルダーの記述は、「取り込みの事後の確認」の3で直す。
````

フェーズ4の2の、道具の単体テストを動かす文は、次の文に置き換える。変えていない派生では動かすものがないが、裁定で道具の派生の版か統合版を残した派生では、確かめる手段が要るためである。

````markdown
派生の版か統合版を残した道具は、`derived-customization.md`の「判断基準」の1に従ってテストする。
````

### 決定5: 派生が道具を変えたときの1文（C）

- **決定**: 新しい節を作らず、`derived-customization.md` の「判断基準」の1（弱める変更はしない・正典へ提案する）に続けて足す

````markdown
配布された道具（`scripts/`）は、弱めない変更も派生で行わずに提案する。やむを得ず変えるときは、正典の同期元のタグから`scripts/tests/`（`test_template_distribution.py`を除く）と`tests/lint/test_tool_contracts.py`を一時的に同じパスへ取り出し、パスを指定して動かす
````

- **依頼書の趣旨から変えた所**: `test_template_distribution.py` を除く。配布しない `build_template_distribution.py` を読めず、フォルダー全体が収集エラーで止まるためである。`test_tool_contracts.py` を加える。ゲートの構成を見るのはこのテストだけである
- **却下案**: 変えた道具と同じ名前のテストだけを取り出す（`steering_state.py` は `steering_lint.py` を読むので、影響を見落とす）

### 決定6: 正典だけの文書（B）

- `scripts/tests/README.md`: 派生の行を消す。同じ行にあった「Python の版を変えた」は、正典の `pyproject.toml` の行へ移す。配られなくなるので「正典だけ:」の印を外し、派生に配らないことを1句で書く
- `docs/procedures/template-distribution.md`: 検証コピーで `uv run pytest scripts/tests` を動かす行を消し、冒頭の文を「正典で動かす」に直す

## 規則の対応表

| 元の規則 | 扱い | 行き先・理由 |
|---|---|---|
| `AGENTS.md`: 道具の単体テストは `uv run pytest` に含まれない。条件は README | 残す（正典）・消す（配布） | 決定3。派生には動かす対象がない |
| README: 道具・テスト・pytest の設定を変えたら動かす | 残す（正典） | 派生の分は消える。pytest の設定を変えても、道具の動きは変わらない |
| README: 派生で、新しい版を同期したら動かす | 消す | 同一性の検査が毎回確かめる |
| README: 派生で、Python の版を変えたら動かす | 移す | 正典の行へ。派生の分は「見つからなくなるもの」の1 |
| README: 同期の道具を変えたら `distribution/tests` も動かす、リリースの前は両方 | 残す | 「正典だけ:」の印だけ外す |
| README: 検証コピーでの実行は `template-distribution.md` に従う | 消す | 検証コピーにテストがない |
| `template-distribution.md`: リリース前などに README の条件で動かす | 残す | 「正典で」を足す |
| `template-distribution.md`: 検証コピーで `scripts/tests` を動かす | 消す | 道具は変換なしで配られ、正典で同じ内容を確かめる。リリースの前に動かす決まりは上の行にある |
| rollout フェーズ4の2: 道具の単体テストも動かす | 直す | 道具の派生の版か統合版を残したときだけに狭める（決定4） |
| rollout 移行: 変えていなければすることはない。フォルダーの記述は事後の確認の3で直す | 残す | 決定4 |
| rollout 移行: 変えていたら2段階（旧パスを消し、新パスへ移す） | 消す | 新パスが配られない。旧パスを消して行を消す所だけ残す |
| rollout 移行: 外していても新パスが追加される | 消す | 追加されない |
| 判断基準の1: 弱める変更はしない・提案する | 残す | 決定5を続けて足す |

## 外すと派生で見つからなくなるもの

1. **派生の Python の版（または OS・git の版）が正典と違うために、道具の動きが変わる場合**: ゲートが毎回動かす `local_quality_gate.py`・`steering_lint.py`・`harness_checksum_lint.py` は、起動できない・落ちるなら気づく。**誤って合格にする間違いと、`steering_state.py` の中断・再開の間違いは見つからない**
2. **派生が道具を変えた場合**: 差分に記録するまで同一性の検査が落ちるので、変えたことには気づく。**記録した後は、壊れていても見つからない**。決定5の1文が頼りである。同一性の検査の道具そのものを変えた場合は、変えたことにも気づけないことがある
3. **派生がゲートの項目を変えた場合**: 項目を減らす・LLM やネットワークのコマンドを足す変更を記録すると、**見つからない**（今は `test_tool_contracts.py` が落ちる）。判断基準の1と `docs/external-automation-policy.md` の禁止は残るが、検査ではない
4. **派生が tasklist のひな形を変え、道具と合わなくなった場合**: ひな形から作ったステアリングで、`steering_lint.py` か状態の操作が落ちたときに気づく

正典側では、どれもこれまでどおりテストする。

## 派生への影響

| 派生の状態 | 影響 |
|---|---|
| v1.14.0 で、変えていない | 裁定0。テストは自動で消える。することはない |
| v1.13.x 以前で、変えていない | v1.13.2 で試し、裁定0。旧い置き場のテストは消え、`scripts/tests/` は一度も入らない。同期 CLI を使えない旧世代は手動経路で、同じ節を使う |
| 道具のテストを変えている・外している | 該当するファイルだけ裁定が出る（1ファイル1件）。配布版（削除）を選び、記録の行を消す |
| 文書や手動のワークフローが `scripts/tests` を指す | 同期では検出されない。事後の確認の3の検索と移行の節で直す。ワークフローが残ると、対象がなく失敗する（既定のワークフローはゲートだけを呼ぶので影響なし） |

## G3 の要否

不要。権限・フック・承認ポリシー・MCP・アダプタの定義は変えない。

## 試行の結果

| 確かめたこと | 結果 |
|---|---|
| 展開しただけの配布物のゲート | 終了コード0（pytest 94件） |
| v1.14.0 → 新しい配布物 | 裁定0、配布物と一致、ゲート成功 |
| v1.13.2 → 新しい配布物 | 裁定0、配布物と一致、ゲート成功 |
| テストを変えた・外した派生（記録あり、記録なし、v1.13.2 の旧い置き場） | 該当するファイルだけ裁定。配布版（削除）でゲート成功 |
| 正典の `uv run pytest`・`scripts/tests` | 230件・177件が成功 |
| 派生で、決定5のとおりにテストを取り出す | 149件が成功 |
| 正典の `uv run pytest distribution/tests` | 53件が成功（配布から外す宣言は最終の文案と同じ） |
| リンク・節名・パス | 新しい切れは0件（移行の節と決定5の文が、配られないパスを名前で挙げる分を除く） |

`uv run pytest` が 236 → 230件になる。テストは変えていない。`test_tech_stack_neutrality.py` が配布の一覧を1ファイルずつ見るためである。

| 文字数 | 前 | 後（段4の指摘対応の後） | 差 |
|---|---|---|---|
| `docs/procedures/` の合計 | 83,139 | 83,116 | −23 |
| 毎回読む量（正典、Claude Code / Codex） | 31,679 / 31,929 | 31,679 / 31,929 | 0 |
| 毎回読む量（派生） | — | — | −104（`AGENTS.md`） |
| 配布物（変換の前） | 351,608（97ファイル） | 274,834（91ファイル） | −76,774（−6） |

## 新しい依存

なし

## 実装上の注意

- テストの `.py`、`pyproject.toml`、`uv.lock`、`scripts/*.py` に差分が出たら、範囲の外である
- 点検で見つけた範囲外の候補: rollout フェーズ5の2「対象に合わせた`local_quality_gate.py`」は、派生がゲートを変える前提に読める。今回は直さず、報告に書く
- `AGENTS.md` の先頭の `UPDATED` は変えない（正典の本文が変わらないため）
