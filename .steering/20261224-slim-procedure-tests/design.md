# 設計書

> [design.md の書き方](../../docs/procedures/steering.md#designmd-の書き方)

## 決定事項

### 決定1: 上位の分類から4件を戻す

- **決定**: 残す14・まとめる33・捨てる56とする（上位の最初の案は14・28・61）。元のテストは戻さず、短い検査に含める。
- **理由**:

| 戻すテスト | 当たる基準 | 戻し方 |
|---|---|---|
| `catalog_defines_state_model_and_on_demand_boundary` | 1（承認ゲート）。人が対象を選ぶまで展開を始めない | 展開手順書の側で、G0・G1 が取り込みより前にあることを見る（M5）。台帳の状態の一覧は捨てる |
| `procedure_defines_bootstrap_authority_and_handoff` | 1（承認ゲート）。G0 と G1 の承認が移行の権限の根拠になる | 同上（M5）。引き渡しの用語は捨てる |
| `procedure_defers_repository_creation_until_after_merge_and_release` | 1（外部への書き込みの承認） | 実行禁止境界の節と条件が、書き込みのコマンドより前にあることを見る（M5） |
| `devcontainer_has_no_aws_defaults` | 4（neo#54 の再発防止）。残す側の正規表現は `AWS_REGION` のような環境変数名を見逃す | 残す側の検査の定数 `AWS_TERMS` に `AWS_` で始まる語を足す。テスト関数の中身は変えない。配布物に該当は今0件 |

- **上位の確認結果による変更**: `development_guidelines_skill_gives_agents_md_precedence` は M11 で確かめないため、捨てる（D10）。`acceptance_connects_to_add_feature_with_single_candidate_gate` と `acceptance_places_neutralization_before_observation_and_cleanup_after` は、順序を M3 と M14 が引き継ぐため、まとめる。
- **却下案**: 台帳の行の検査（`every_catalog_row_has_unique_remote_and_required_values`）も戻す案。台帳を読むスクリプトがなく、基準2に当たらないため捨てる。新テンプレートを有効にしてから旧設定を解除する順序も、承認ではなく利用者の不便を避ける順序で、設定は戻せるため捨てる。
- **更新が要る永続文書**: なし

### 決定2: 守る内容ごとに7ファイルへまとめる

- **決定**: 承認と外部への書き込みの検査を、新しい `tests/procedures/test_approval_gates.py` に集める。`test_derived_project_rollout.py`・`test_distill_procedure.py`・`test_setup_project_procedure.py`・`test_template_distribution_procedure.py` は消す。残る6ファイルは名前を変えずに縮める。
- **理由**: 承認の検査は3つの手順書で同じ形（番号付きの手順の前後関係）になり、補助関数を1つにできる。
- **却下案**: 文書ごとの分け方を保つ案。1〜2件のファイルが並び、補助関数の写しが残る。
- **manifest**: `forbidden_paths` から消すファイルのうち載っている2つ（`test_derived_project_rollout.py`・`test_template_distribution_procedure.py`）を外す。新しいファイルは配布しない文書を読むため、代わりに1行足す。`test_template_distribution.py` の名前の確認も同じように差し替える。
- **更新が要る永続文書**: なし

### 決定3: 位置と構造で確かめ、文の一致は使わない

- **決定**: 見出し、番号付きの手順、表、設定値、スクリプトの解析関数を使う。順序の検査に要る語（最終ゲート、push、承認、確認など）だけは文書の語を見る。
- **理由**: 言い換えに強くするため。ただし、語を保ったまま文の意味だけを逆にする変更は見逃す。これは段4の文書レビューで見る。
- **文言でしか確かめられない例外**: headless mode の禁止（M13）、未コミットの作業を壊さない規則（M6）、受け入れの権限モードと信頼の削除（M14）、ステップ5で push しない規則と承認を待つ規則（M3・M4）、人の判断と書き込みの前の条件（M5）、アダプタが承認と訂正に触れること（M15）。
- **更新が要る永続文書**: なし

### まとめた後のテスト（30関数の見込み）

残す14件に、次の16関数を足す。M1 の一部は既存の関数への追加である。

| 記号 | ファイル（`tests/` 以下） | 守る内容と確かめ方 | 基準 | 関数 |
|---|---|---|---|---|
| M1 | `procedures/test_add_feature_ordering.py` | 各ステップが自分のフェーズだけを消化する。段1〜4の行がテンプレートのフェーズ3にあること（残す `template_phase_headings_…` へ追加）と、ステップ5の終了条件が実装フェーズに限られること | 2 | 1 |
| M2 | 同上 | 見本の作業状態を `steering_lint.parse_task_state` に当て、エラーがなく、状態が有効な値であること（節がないとエラーも値も空になるため両方を見る） | 2 | 1 |
| M3 | `procedures/test_approval_gates.py` | add-feature の承認ゲートの見出しは4.5だけで、回答を待つ項目が実装へ進む項目より前にある。ステップ5では push しない。8-A・8-B と受け入れ手順の接続の節で、最終ゲートが push と PR より前にある | 1 | 2 |
| M4 | 同上 | setup-project で、確認が、訂正の編集と push より前にあり、ゲートがその前にある。文書ごとの承認ゲートの節がある | 1 | 1 |
| M5 | 同上 | 展開手順書の G0・G1 が取り込みのフェーズより前にあり、G4 のマージが人の判断である。配布手順書の実行禁止境界の節と条件が、書き込みのコマンドより前にある | 1 | 2 |
| M6 | 同上 | 展開で、未コミットの変更がある checkout を上書きしない（1行の検査） | 1に準じる（取り消しにくい操作） | 1 |
| M7 | `procedures/test_derived_customization.py` | 「書式」の例の表を `harness_checksum_lint.parse_deviation_rows` に当て、2行と全列を読めること | 2 | 1 |
| M8 | 同上 | 外部自動化ポリシーを参照する配布ファイルが、一覧の行にすべてあること | 3 | 1 |
| M9 | 同上 | 配布される `tests/` のディレクトリが、AGENTS.md の一覧にすべてあること | 3 | 1 |
| M10 | `procedures/test_tech_stack_neutrality.py` | `local_quality_gate.COMMANDS` の道具とスクリプトが、AGENTS.md の必須コマンドの節にすべてあること | 3 | 1 |
| M11 | `procedures/test_skill_norm_alignment.py` | スキルに `develop` ブランチ、Git Flow の採用、自動起動の GitHub Actions、旧い用語がないこと（1つの正規表現の検索） | 4（neo#58）、1（外部自動化） | 1 |
| M12 | 同上 | TypeScript の例を持つスキルのファイルに、例である注記があること（全ファイルを1件で見る） | 4（neo#54） | 1 |
| M13 | `adapters/test_harness_acceptance.py` | 残す `acceptance_forbids_metered_headless_modes` の中身を保ち、展開・distill・add-feature・配布の手順書を足して1件にする | 1（外部自動化ポリシー） | 0（追加） |
| M14 | 同上 | 既定の権限モード、3ハーネスの中立化、中立化できないときの扱いと、信頼の削除。中立化の節が観察より前、後片付けの節が後にあること | 1（権限） | 1 |
| M15 | `adapters/test_kiro_adapter.py` | Codex のスキル5つが手順書を参照し、Codex と Kiro の add-feature がステップ4.5で回答を待つこと | 1、3 | 1 |

関数の数は、残す14 + 追加16 = 30 になる。

#### M11 で見つけられなくなる書き方

- 自動起動は、`on:` の次が `workflow_dispatch` 以外なら落とす。イベント名を並べないので、`pull_request_target` や `workflow_run` も見つかる。先頭が `workflow_dispatch` でも、同じ字下げで `push:` などを足せば落ちる。`- workflow_dispatch` のリスト形式に足したものは見つけない。`on: [workflow_dispatch]` は手動だけでも落ちる。
- コードブロックの内と外を区別しない。地の文の行が `on: [push]` で始まれば、説明でも落ちる。
- `develop` は単独の語をすべて禁じる。英文の動詞として書いても落ちる（今は0件）。
- 検査器自体の陽性例・陰性例のテスト（58例）はなくなる。S-AC2 の確認で、各種類を1回ずつ崩して確かめる。

### まとめるもののうち、引き継がない部分

| 今のテスト | 引き継がない内容 | 理由 |
|---|---|---|
| `step8b_defines_a_noncircular_g3_order` | 循環しない根拠の説明、やり直しの起点、記録先 | 説明文の一致である。手順の順序は M3 が全部見る |
| `commit_unit_and_timing_in_the_neutral_procedure` | コミットに「未コミットの変更すべて」を含めること | 承認の規則ではない。漏れは最終ゲートの tree と PR の tree の照合で分かる |
| `acceptance_criteria_verification_methods_are_planned_without_a_new_gate` | 確認方法の3区分、PR とテンプレートの欄 | 進め方の説明と文書の欄である。承認ゲートを増やさないことは M3 が見る |
| `work_unit_defines_branch_commit_pr_and_exception` | main へ直接コミットしないという文、コミットの単位、Issue とステアリングを作らない例外 | 文の一致である。push の前の承認は M4 が見る |
| `devcontainer_has_no_aws_defaults` | Claude Code の feature が残ること | G3 の対象を変えないための1回限りの確認で、4つの基準に当たらない。変更は差分のレビューで見る |
| `catalog_…`、`procedure_defines_bootstrap_…` | 台帳の状態の一覧、引き渡しの用語 | 読むスクリプトがない |

### 捨てるもの: 基準に当たらない理由

| 記号 | 内容 | 理由 |
|---|---|---|
| D1 | add-feature の判定基準、消化の説明、8-A と 8-B の説明、やり直しの手順、検証者の観点、段2の代替観察 | 進め方の説明文の一致で、読むスクリプトがない。フェーズの分担の構造は残す側と M1 が見る。push の順序は M3 が見る |
| D2 | 残す・外すの既定、記録の使い方、改名の説明、devcontainer の表現 | 説明文の一致である。派生での変更は、ハーネスゾーンのファイルなら同一性の検査が、有料自動化の混入なら有料自動化 lint が見る。混在・プロジェクトのゾーンは同一性の検査の対象外である。改名の旧名の不在は `test_workflow_structure.py` が見る。配布する workflow の追加は、manifest の完全な一覧の差分としてレビューで見える |
| D3 | 台帳の列・行・分類、preflight の記録欄、manifest の分類 | 台帳を読むスクリプトがない。記録欄の文言の一致である |
| D4 | distill の重複検査、同期の順序、記録の書式 | 重複検査とパスの規則は `scripts/check_pr_file_overlap.py` の単体テストが見る。ほかは説明文の一致である |
| D5 | setup-project の節の一覧、聞き取りの項目、空のテンプレートの扱い、PRD のスキルとテンプレート | 文書の内容である。M4 が使う節は、なくなれば M4 が落ちる |
| D6 | ステアリングの追跡の文、例外の文、postCreate、設計テンプレートの言語、工程ガイド、`.gitignore` の例 | 追跡の実体は `tests/lint/test_steering_tracking.py`、AWS の語は残す側の検査が見る。postCreate の道具の導入は、基準に当たる規則も、実際に問題が起きた記録も確かめておらず、差分のレビューで見る。ほかは文書の内容である |
| D7 | 初回公開の設定の順序、継続更新とロールバック、証跡、実行パラメータ | 手順の文とコマンドの一致である。初回公開は済んでいる。書き込みの前の条件は M5 が見る |
| D8 | 受け入れの fixture、状態の操作、各ハーネスの節、記録テンプレートの欄 | 文の一致である。Stop フックの不在は `test_stop_hook_absence.py`、状態の操作は `steering_state.py` の単体テストが見る。中立化と後片付けの位置は M14 が見る |
| D9 | Kiro の README の語 | 文書の内容である。権限とフックの設定値は、残す `cli_sdd_agent_…` が見る |
| D10 | development-guidelines の SKILL.md が AGENTS.md を優先する旨 | 説明文の一致であり、基準1〜4に当たらない。スキルの例が規範に反しないことは M11 が見る。優先の記述は文書レビューで見る |
| D11 | ruff の例外の設定（`per-file-ignores`）がないこと | 例外の設定を禁じる規則は手順書になく、実際に問題が起きた記録も確かめていないため、基準1〜4に当たらない。`pyproject.toml` は混在ゾーンで、派生の同一性の検査の対象外なので、捨てると例外の追加を機構では見つけられない。正典でも派生でも、`pyproject.toml` の差分のレビューで見る。必要な規則の選択（E・F・I）は、残す `ruff_rule_selection_is_explicit` が見る |

### 対応表（103件）

#### `procedures/test_add_feature_ordering.py`（24件）

| 今のテスト | 行き先 |
|---|---|
| `neutral_step_sequence_and_claude_approval_binding` | 残る |
| `step4_judges_whether_g3_acceptance_is_required` | 捨てる: D1 |
| `step5_loop_consumes_the_implementation_phase_only` | 捨てる: D1 |
| `step5_has_no_unqualified_termination_condition` | まとめる: M1 |
| `step6_entry_condition_and_gate_phase_consumption` | 捨てる: D1 |
| `step7_consumes_the_retrospective_and_docs_phase` | 捨てる: D1 |
| `step7_reviews_docs_it_updates_without_returning_to_step6` | 捨てる: D1 |
| `step8_keeps_the_default_flow_and_branches_only_for_g3` | 捨てる: D1 |
| `step8b_defines_a_noncircular_g3_order` | まとめる: M3 |
| `step8b_retry_reruns_the_verification_stages` | 捨てる: D1 |
| `step4_g3_criterion_excludes_prose_only_adapter_edits` | 捨てる: D1 |
| `template_phase_headings_declare_their_owning_step` | 残る |
| `template_verification_phase_lists_the_four_stages` | まとめる: M1 |
| `template_keeps_procedural_actions_out_of_checkboxes` | 残る |
| `validator_scopes_task_check_to_the_implementation_phase` | 捨てる: D1 |
| `validator_does_not_flag_legitimately_pending_tasks` | 捨てる: D1 |
| `validator_flags_a_premature_complete_state` | 捨てる: D1 |
| `stage2_replaces_skipping_with_alternative_observation` | 捨てる: D1 |
| `claude_adapter_does_not_depend_on_a_specific_verify_skill` | 残る |
| `acceptance_criteria_verification_methods_are_planned_without_a_new_gate` | まとめる: M3 |
| `commit_unit_and_timing_in_the_neutral_procedure` | まとめる: M3 |
| `g3_criterion_enumerates_included_and_excluded_settings` | 捨てる: D1 |
| `example_steering_follows_the_current_templates` | 残る |
| `example_tasklist_records_the_work_state_in_the_fixed_format` | まとめる: M2 |

#### `procedures/test_derived_customization.py`（12件）

| 今のテスト | 行き先 |
|---|---|
| `keeping_is_the_default_and_passing_checks_is_not_a_reason` | 捨てる: D2 |
| `every_metered_lint_path_is_covered_by_the_removal_tables` | 残る |
| `paths_in_the_removal_tables_exist` | 残る |
| `external_policy_row_names_references_outside_the_two_procedures` | まとめる: M8 |
| `customization_procedure_defines_the_record_format` | まとめる: M7 |
| `rollout_uses_the_record_from_planning_to_pr` | 捨てる: D2 |
| `rollout_separates_derived_changes_from_upstream_updates` | 捨てる: D2 |
| `rollout_explains_the_workflow_rename` | 捨てる: D2 |
| `manifest_distributes_only_the_renamed_workflow` | 捨てる: D2 |
| `app_test_location_is_defined_where_the_layout_is_decided` | まとめる: M9 |
| `rollout_does_not_call_the_default_devcontainer_aws_specific` | 捨てる: D2 |
| `ruff_has_no_per_file_exceptions` | 捨てる: D11 |

#### `procedures/test_derived_project_rollout.py`（8件）

| 今のテスト | 行き先 |
|---|---|
| `catalog_uses_remote_as_unique_key_and_defines_classifications` | 捨てる: D3 |
| `every_catalog_row_has_unique_remote_and_required_values` | 捨てる: D3 |
| `catalog_defines_state_model_and_on_demand_boundary` | まとめる: M5（戻す） |
| `procedure_defines_unit_preflight_and_manifest` | 捨てる: D3 |
| `preflight_fixes_remote_freshness_and_concurrency_contracts` | 捨てる: D3 |
| `procedure_defines_bootstrap_authority_and_handoff` | まとめる: M5（戻す） |
| `procedure_protects_dirty_worktrees_and_target_history` | まとめる: M6 |
| `procedure_requires_local_and_interactive_validation_without_paid_automation` | まとめる: M13 |

#### `procedures/test_distill_procedure.py`（8件）

| 今のテスト | 行き先 |
|---|---|
| `defines_planned_and_actual_two_stage_overlap_checks` | 捨てる: D4 |
| `requires_empty_intersections_and_three_resolution_methods` | 捨てる: D4 |
| `uses_stable_identifiers_and_real_pr_numbers` | 捨てる: D4 |
| `defines_canonical_sync_order_and_record` | 捨てる: D4 |
| `keeps_paid_or_remote_automation_out_of_required_path` | まとめる: M13 |
| `requires_active_branch_inventory_even_for_one_plan` | 捨てる: D4 |
| `defines_canonical_path_rules_and_rename_handling` | 捨てる: D4 |
| `defines_sync_record_location_and_template` | 捨てる: D4 |

#### `procedures/test_setup_project_procedure.py`（11件）

| 今のテスト | 行き先 |
|---|---|
| `procedure_has_required_sections` | 捨てる: D5 |
| `work_unit_defines_branch_commit_pr_and_exception` | まとめる: M4 |
| `correction_requires_approval_before_edit_and_separate_commit` | まとめる: M4 |
| `step0_has_interview_path_with_project_purpose` | 捨てる: D5 |
| `empty_template_is_not_treated_as_existing_document` | 捨てる: D5 |
| `step7_runs_gate_without_steering_and_confirms_before_push` | まとめる: M4 |
| `claude_adapter_binds_the_procedure_and_approval_tools` | 残る |
| `codex_and_kiro_adapters_follow_the_whole_procedure` | まとめる: M15 |
| `codex_adapter_note_has_no_undistributed_plan_reference` | 捨てる: D5 |
| `prd_skill_does_not_require_initial_requirements_file` | 捨てる: D5 |
| `prd_template_has_project_purpose_and_its_metrics` | 捨てる: D5 |

#### `procedures/test_skill_norm_alignment.py`（5件）

| 今のテスト | 行き先 |
|---|---|
| `targets_cover_design_skills_and_every_harness` | まとめる: M11 |
| `skills_do_not_default_to_norm_violations` | まとめる: M11 |
| `development_guidelines_skill_gives_agents_md_precedence` | 捨てる: D10 |
| `detector_flags_norm_violations` | まとめる: M11 |
| `detector_ignores_compliant_text` | まとめる: M11 |

#### `procedures/test_tech_stack_neutrality.py`（11件）

| 今のテスト | 行き先 |
|---|---|
| `harness_required_commands_stay_in_the_harness_tools_layer` | まとめる: M10 |
| `agents_md_states_that_steering_is_tracked_by_git` | 捨てる: D6 |
| `agents_md_refers_to_the_setup_project_exception` | 捨てる: D6 |
| `aws_does_not_appear_in_distributed_files` | 残る |
| `devcontainer_has_no_aws_defaults` | まとめる: 残す側の `aws_does_not_appear_in_distributed_files`（戻す） |
| `post_create_installs_harness_tools_only` | 捨てる: D6 |
| `ruff_rule_selection_is_explicit` | 残る |
| `typescript_examples_are_marked_as_examples` | まとめる: M12 |
| `architecture_template_has_no_default_language` | 捨てる: D6 |
| `process_guide_does_not_adopt_specific_tools_by_default` | 捨てる: D6 |
| `gitignore_example_keeps_steering_tracked` | 捨てる: D6 |

#### `procedures/test_template_distribution_procedure.py`（5件）

| 今のテスト | 行き先 |
|---|---|
| `procedure_defers_repository_creation_until_after_merge_and_release` | まとめる: M5（戻す） |
| `procedure_enables_new_template_before_disabling_canonical_template` | 捨てる: D7 |
| `procedure_covers_initial_update_and_rollback_without_history_rewrite` | 捨てる: D7 |
| `procedure_requires_local_deterministic_and_tracking_evidence` | 捨てる: D7 |
| `procedure_initializes_safe_parameters_and_shows_initial_push` | 捨てる: D7 |

#### `adapters/test_harness_acceptance.py`（13件）

| 今のテスト | 行き先 |
|---|---|
| `acceptance_connects_to_add_feature_with_single_candidate_gate` | まとめる: M3 |
| `acceptance_replaces_stop_sentinel_with_active_read_only_fixture` | 捨てる: D8 |
| `acceptance_exercises_full_state_lifecycle_and_profiles` | 捨てる: D8 |
| `each_harness_requires_read_only_response_to_finish_without_block` | 捨てる: D8 |
| `acceptance_forbids_metered_headless_modes` | 残る |
| `acceptance_template_can_record_not_applicable_items` | 捨てる: D8 |
| `acceptance_requires_default_permission_mode_before_launch` | まとめる: M14 |
| `neutralization_covers_every_harness` | まとめる: M14 |
| `neutralization_records_capability_gap_with_substitute_gate` | まとめる: M14 |
| `cleanup_blocks_trust_reuse_on_deterministic_paths` | まとめる: M14 |
| `deterministic_path_recheck_belongs_to_the_pre_launch_section` | 捨てる: D8 |
| `acceptance_places_neutralization_before_observation_and_cleanup_after` | まとめる: M14 |
| `template_records_permission_mode_and_trust_state` | 捨てる: D8 |

#### `adapters/test_kiro_adapter.py`（6件）

| 今のテスト | 行き先 |
|---|---|
| `all_kiro_skills_have_valid_metadata_and_procedure_reference` | 残る |
| `steering_and_add_feature_cover_kiro_control_points` | まとめる: M15 |
| `ide_subagents_are_read_only_and_reference_neutral_procedures` | 残る |
| `cli_sdd_agent_inherits_core_resources_and_configures_controls` | 残る |
| `readme_documents_ide_cli_trust_permissions_and_differences` | 捨てる: D9 |
| `readme_uses_replaceable_fixture_values` | 捨てる: D9 |

### 見込みの前後

| 量 | 前 | 後（見込み） |
|---|---|---|
| ファイル | 10 | 7 |
| テスト関数 | 103 | 30 前後 |
| 展開後の件数 | 310 | 135 前後（うち101件は、残す AWS の検査がファイルごとに数えるもの） |
| 行数 | 1,904 | 600〜750 |
| 文字数 | 68,713 | 22,000〜28,000 |
| pytest 全体 | 712件、実時間 35.8秒 | 時間は増えない |

増えるファイルは `test_approval_gates.py` の1つである。4つのファイルを1つにまとめる先になる。

### 派生への影響

対象の10ファイルも新しいファイルも配布しない。manifest で変えるのは `forbidden_paths` だけで、`include_paths`・`zones`・変換は変えない。このため配布物に差は出ない見込みで、S-AC5 で確かめる。派生の側の作業はない。

## 新しい依存

なし

## 実装上の注意

- 「残す」と「まとめる先として足す」が重なる2件（`template_phase_headings_…`、`acceptance_forbids_…`）は、今の検査を1つも消さずに足す。
- テストのために文書を直す必要が出たら、直さずに報告する。
- 契約テストの基準の5項目のうち「秘密情報の扱い」は、対象のテストに検査がない。今回は足さずに報告する。
