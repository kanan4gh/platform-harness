# 設計書

## 決定事項

### 決定1: 移し先は `scripts/tests/`。配布物の生成のテストも `scripts/tests/` に置く

- **決定**: 下の表のとおり移す。`tests/distribution/test_template_distribution.py` は、上位の案の `distribution/tests/` ではなく `scripts/tests/` へ移し、`forbidden_paths` に入れて正典専用のままにする。`distribution/tests/` は重い同期のテストだけのままにする。
- **理由**:
  - `testpaths = ["tests"]` の外へ出すだけで、設定とゲートを変えずに外れる。`Path(__file__).parents[2]` もそのまま使える。
  - 型検査の対象は `tests`・`scripts`・フック、有料自動化 lint の対象は `tests`・`scripts` などで、`distribution/` はどちらにも入らない。`distribution/tests/` へ移すと、688行のファイルが両方の検査から外れる。`scripts/tests/` なら減らない。
  - `scripts/` には正典専用の道具（`build_template_distribution.py` など）が既にあり、テストを道具と同じ側に置ける。
  - 「軽いテストは `scripts/tests` で全部、重い同期のテストは `distribution/tests`」と、コマンドも2本で済む。
- **却下案**: `addopts` やマーカーで除く、ゲートが変更を見て自動で足す（設定とコードが増える）。`distribution/tests/` へ移す（上の検査の範囲が減る）。`pyproject.toml` の `include` に `distribution` を足す（混在ゾーンで、派生での統合が要る）。

| 今のファイル | 移す関数（展開後の件数） | 毎回残す関数 | 移し先 |
|---|---|---|---|
| `tests/lint/test_steering_lint.py` | 全部（68件） | なし | `scripts/tests/` |
| `tests/lint/test_steering_state.py` | 1関数以外（28件） | `test_template_shapes_pass_transitions_and_lint`（2件） | `scripts/tests/` |
| `tests/lint/test_metered_automation_lint.py` | 1関数以外（14件） | `test_repository_policy_scans_active_surfaces_but_not_nested_worktrees` | `scripts/tests/` |
| `tests/hooks/test_remind_tasklist_update.py` | 全部（76件） | なし | `scripts/tests/` |
| `tests/scripts/test_check_pr_file_overlap.py` | 全部（25件） | なし | `scripts/tests/` |
| `tests/scripts/test_harness_checksum_lint.py` | 全部（21件） | なし | `scripts/tests/` |
| `tests/scripts/test_local_quality_gate.py` | 3関数以外（24件） | `test_command_list_has_no_llm_github_or_network_commands`、`test_command_list_runs_completion_steering_lint_once`、`test_command_list_runs_harness_checksum_lint_once_without_steering_target` | `scripts/tests/` |
| `tests/distribution/test_template_distribution.py` | 5関数以外（33件） | `test_real_manifest_is_exact_and_keeps_only_example_steering`、`test_real_manifest_paths_and_transform_preconditions_match_worktree`、`test_real_manifest_removes_references_to_canonical_only_documents`、`test_real_manifest_zones_cover_include_paths`、`test_starter_ignore_rules_are_owned_by_their_directory` | `scripts/tests/`（正典専用） |

合計は、正典で289件、配布物で256件を移す。

残す・移すの分類は、本体を読んだ結果、上位の案と同じである。`test_hook_scripts_are_loadable_on_python39` と `test_steering_lint_is_loadable_on_python39` は、実物のフックと lint を読むため残す案も検討した。読むのは道具の本体だけで、道具を変えなければ結果は変わらないので、基準どおり移す。

### 決定2: 残すテストは小さい2ファイルへまとめる

- **決定**: 状態遷移・有料自動化・ゲートの構成の5関数（6件）を `tests/lint/test_tool_contracts.py`（配布する）へ、配布の一覧の5関数を `tests/distribution/test_template_manifest.py`（正典専用。`forbidden_paths` に足す）へまとめる。道具は、`scripts/` を `sys.path` に1回足して `importlib.import_module` で読む。
- **理由**: 今のファイルに残すと、移した側と同じ名前になって収集エラーになり、`load_module` などの補助関数の写しも3つ増える。まとめると、配布物の `tests/hooks/` と `tests/scripts/` がなくなり、一覧も短くなる。
- **補助関数**: `filled_template`・`history_body` と旧い形の定数は、残す関数だけが使うので一緒に移す。`pause` は両方が使うため、残す側は `state_mod.pause_text` を直接呼ぶ。`git` は短い写しが1つだけ増える（`test_starter_ignore_rules_...` が使う）。
- **残すテストの本体の変更**: 上の `pause` と `steering_lint` の読み込み、`test_real_manifest_is_exact_...` が確かめる正典専用テストのパス（新パスへ）だけ。
- **却下案**: 共通の `conftest.py` を作る（全テストに効き、1つの補助のために仕組みが増える）。

### 決定3: 動かす条件とコマンドは `scripts/tests/README.md` にだけ書く

- **決定**: 新しい `scripts/tests/README.md`（配布する）に次の文を書く。

  > # 道具の単体テスト
  >
  > ハーネスの道具の動きを、合成した入力で確かめるテストである。道具が変わらなければ結果も変わらないため、毎回のローカル品質ゲートには含めない。次のときに、リポジトリのルートで動かす。
  >
  > | 動かすとき | コマンド |
  > |---|---|
  > | 道具（`scripts/`、`.claude/hooks/`、`scripts/metered_automation_policy.json`、`distribution/template-manifest.json`）か、このディレクトリのテストを変えた | `uv run pytest scripts/tests` |
  > | `pyproject.toml` の pytest の設定を変えた | `uv run pytest scripts/tests` |
  > | 派生で、正典の新しい版を同期した、または Python の版を変えた | `uv run pytest scripts/tests` |
  > | 正典だけ: 同期の道具（`scripts/sync_derived_project.py`）、それが読む `scripts/build_template_distribution.py`・`scripts/harness_checksum_lint.py`・`distribution/template-manifest.json`、または同期のテストを変えた | 上に加えて `uv run pytest distribution/tests`（数分かかる） |
  > | 正典だけ: リリースの前 | 両方 |
  >
  > `tests/` とは別のコマンドで動かす。道具のテストはここに置き、リポジトリの実物（文書・設定・一覧）を見る検査は `tests/` に置く。

- **理由**: テストの隣にあり、道具を変える人が見つけやすい。正典と派生の両方に届く。毎回読む文書が増えない。P19 の同期のテストの条件もこの表に入り、ほかの道具だけを変えたときは重いテストが要らない。
- **指す側**:
  - `AGENTS.md`「ハーネスの必須コマンド」のコードブロックの直後に1行:「道具(`scripts/`・`.claude/hooks/` 等)の単体テストは、上の `uv run pytest` に含まれない。道具を変えたときなどに動かす。条件とコマンドは `scripts/tests/README.md` にある。」コードブロックに入れると、段1で毎回動くため入れない。`add-feature.md` は変えない。
  - `docs/procedures/derived-project-rollout.md` フェーズ4に1項目、`docs/procedures/template-distribution.md`「原則」（条件とコマンドを消して参照にする）と「配布物の生成とローカル検証」の項目5（検証コピーでも `uv run pytest scripts/tests` を動かす。これまではゲートに含まれていたため）、`.claude/README.md` のフックの節、`distribution/tests/test_sync_derived_project.py` の docstring。
- **却下案**: `derived-customization.md` に書く（派生のカスタマイズの文書で、正典の条件が混ざる）。`docs/procedures/` に新しい手順書を作る（SDD の手順ではない）。`AGENTS.md` に全部書く（毎回読む量が増える）。
- **動かし忘れが見つかる場所**: まず、段1がこの節を対象にするため、著者がそこで気づく。段3・段4のレビューでも差分から気づける。すり抜けた場合は、正典ではリリースの前の実行、派生では同期の後の実行で見つかる。ゲートも道具の実物（steering lint・有料自動化 lint・同一性の検査・ゲート自身）を実行し、型検査もするので、起動しない・型が合わない程度の壊れ方はその場で落ちる。細かい動きの誤りは、リリースの前まで main に残りうる。新しい仕組みは足さない。

### 決定4: C の6件

| テスト | 扱い |
|---|---|
| `test_legacy_workflow_name_does_not_coexist` | 残す（上位の案の理由のとおり） |
| `test_workflow_warns_that_it_is_optional_and_manual` | 捨てる。手動だけで動くことは `test_workflow_is_manual_only` が見る |
| `test_pr_template_requires_local_and_interactive_evidence` | 捨てる。文言の一致である |
| `test_codex_has_no_hook_registration_or_stop_script` | `test_no_adapter_registers_or_contains_stop_hook` にまとめる |
| `test_kiro_cli_has_no_stop_hook_or_stop_script` | 同上 |
| `test_no_adapter_contains_stop_hook_implementation` | 同上 |

- まとめた1件は、`.codex/hooks.json` の不在、`.kiro/agents/sdd.json` に `hooks` がないこと、3アダプタの `hooks/check_tasklist_complete.py` の不在を確かめる。
- Kiro を別の関数に残す案は採らない。派生が `.kiro/` を外すときに直す箇所は、同じファイルの1か所のままである。

### 決定5: 旧版の派生が取り込むとき

- **派生が変えていない場合**: 同期 CLI が旧パスを `delete`、新パスを `add` にする。裁定は要らない。`pyproject.toml` と `uv.lock` を変えないので、混在ゾーンの統合もない。
- **移したテストを派生が変えて記録している場合**: 旧パスは裁定になる。新パスは自動で追加され、裁定の選択肢には出ない。派生の変更を残すなら、同期の後に新パスへ移し、記録の対象も新パスに直す。旧パスの派生版を残すと、毎回のゲートで動き続ける。
- **移したテストを「削除」と記録している場合**: 除外は新パスへ引き継がれず、テストが追加される。毎回のゲートでは動かないので実害は小さい。
- **`scripts/metered_automation_policy.json` を変えて記録している場合**（アダプタを外した派生など）: 裁定になる。`exclude_paths` の専用テストのパスを新パスへ直さないと、見本の違反で有料自動化 lint が落ちる。ゲートが必ず検出する。
- **手動の経路で旧パスが残った場合**: 有料自動化の専用テストだけは、除外のパスが変わるため lint が落ちて気づく。ほかは毎回のゲートで動き続け、道具を変えない間は成功する（遅いだけ）。フェーズ3の「事前の確認と手動経路」の改名の規則で消す。
- **手順書に足す規則**: `derived-project-rollout.md` の版ごとの移行に「道具の単体テストの移動への移行」を短く足す。書くのは、一般の規則から分からない2点（変更の新パスへの引き継ぎ、`exclude_paths` の直し）だけにする。同期スクリプトは変えない。

### 決定6: 参照の修正

- `distribution/template-manifest.json`: `include_paths`（7件を新パスへ、`tests/lint/test_tool_contracts.py` と `scripts/tests/README.md` を足す）、`forbidden_paths`（`scripts/tests/test_template_distribution.py`・`tests/distribution/test_template_manifest.py`）、`zones`（空になる `tests/hooks/`・`tests/scripts/` を消す。`scripts/tests/` は既存の `scripts/` に入るので足さない）
- `scripts/metered_automation_policy.json`: `exclude_paths` の1ファイルだけを `scripts/tests/test_metered_automation_lint.py` へ
- `docs/external-automation-policy.md`: worktree の除外を固定するテストを `tests/lint/test_tool_contracts.py` へ
- `AGENTS.md`「アプリのテストの置き場」: 一覧から `hooks/`・`scripts/` を消す
- `docs/procedures/derived-customization.md`「修正箇所の一覧」: 前文、`CLAUDE.md`・`.claude/`、`.github/pull_request_template.md`（落ちる検査はなくなる。外さない理由は証跡の置き場であること）、`.github/workflows/local-quality-gate.yml`（PR テンプレートの検査の記述を消す）。触れる行と `.codex`・`.agents`・`.kiro` の行は、配布物のコピーで実際に外して確かめ直す
- `docs/procedures/derived-project-rollout.md`: ワークフローの改名の節は、`test_workflow_structure.py` のパスも旧名の検査も変わらないため直さない
- `tests/lint/test_worktree_scan_exclusion.py`: 見本のパスの文字列を新パスへ

## 見込み

| 項目 | 前 | 後（見込み） |
|---|---|---|
| 毎回のゲートの件数（正典） | 534 | 241 |
| 毎回のゲートの件数（配布物） | 361 | 101 |
| 外したテストの件数（正典 / 配布物。同期の53件を除く） | — | 289 / 256 |
| pytest の時間（正典。変更前は1回の実測） | 約38秒 | 数秒 |
| `AGENTS.md` の文字数 | 8,557 | 約8,650（1行足し、一覧から2つ消す） |
| `add-feature.md` / `steering.md` の文字数 | 16,110 / 7,191 | 変更なし |

## 新しい依存

なし

## 実装上の注意

- ファイルの移動、`template-manifest.json`、`metered_automation_policy.json` は同じコミットに入れる。分けると途中のコミットでゲートが落ちる。
- `scripts/tests/README.md` は有料自動化 lint の対象なので、禁止されたコマンドの実例を書かない。
- 互いに独立した長い検証は、並行して動かす。時間の計測（S-AC8）だけは単独で続けて動かす。
