"""道具と、リポジトリの実物(ゲートの構成・設定・テンプレート)の組合せを毎回確かめる契約。

道具の動きだけを合成した入力で確かめる単体テストは scripts/tests/ にある。
"""

from __future__ import annotations

import importlib
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[2]
SCRIPTS = str(ROOT / "scripts")
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)

gate = importlib.import_module("local_quality_gate")
lint = importlib.import_module("metered_automation_lint")
lint_mod = importlib.import_module("steering_lint")
state_mod = importlib.import_module("steering_state")

LINT_PATH = ROOT / "scripts" / "metered_automation_lint.py"
TIMESTAMP = "2026-07-28T10:00:00+09:00"


def test_command_list_has_no_llm_github_or_network_commands() -> None:
    forbidden = {"claude", "codex", "kiro", "gh", "curl", "wget"}
    executables = {token for command in gate.COMMANDS for token in command.argv}
    assert executables.isdisjoint(forbidden)
    assert all("http://" not in token and "https://" not in token for token in executables)


def test_command_list_runs_completion_steering_lint_once() -> None:
    steering_commands = [
        command
        for command in gate.COMMANDS
        if "scripts/steering_lint.py" in command.argv
    ]
    assert len(steering_commands) == 1
    assert steering_commands[0].argv[-1] == "--require-complete"


def test_command_list_runs_harness_checksum_lint_once_without_steering_target() -> None:
    for commands in (gate.COMMANDS, gate.commands_for("20260728-explicit")):
        checksum_commands = [
            command
            for command in commands
            if "scripts/harness_checksum_lint.py" in command.argv
        ]
        assert len(checksum_commands) == 1
        assert checksum_commands[0].argv[-1] == "scripts/harness_checksum_lint.py"


def test_repository_policy_scans_active_surfaces_but_not_nested_worktrees() -> None:
    # メンバーシップではなく実際の走査結果で固定する。exclude_paths に `.claude/commands`
    # のような指示面を足すと、このテストが落ちる(過剰除外ガードは1階層しか審査しないため、
    # 複数階層のディレクトリ除外を機械的に捕捉できるのはこの経路だけ)。
    root = LINT_PATH.parents[1]
    policy = lint.load_policy(LINT_PATH.with_name("metered_automation_policy.json"))

    targets = {path.relative_to(root) for path in lint.iter_target_files(root, policy)}

    assert Path(".claude/commands/add-feature.md") in targets
    codex_skills = {path.relative_to(root) for path in root.glob(".agents/skills/*/SKILL.md")}
    assert codex_skills
    assert codex_skills <= targets
    assert not [path for path in targets if path.parts[:2] == (".claude", "worktrees")]


# --- テンプレートの形(説明の節を外した新しい形と、説明の節を持つ旧い形) ---

TEMPLATE_PATH = ROOT / "docs" / "procedures" / "templates" / "tasklist.md"
# 説明をsteering手順へ移す前のテンプレートが持っていた節。過去のステアリングはこの形のまま残る
LEGACY_GUIDANCE = """## タスク管理の原則

- `active`: 作業系列が継続中。未完了を許容する
- 最終品質ゲート、コミット、G3受け入れ記録、push、PRはチェックボックスにしない

### フェーズとadd-featureステップ

| フェーズ | 消化するステップ |
|---|---|
| 実装フェーズ（フェーズ1〜N） | ステップ5 |

---

"""


def filled_template(*, legacy: bool) -> str:
    """本物のテンプレートのプレースホルダーを記入値に置き換える。"""
    text = TEMPLATE_PATH.read_text(encoding="utf-8")
    text = text.replace("{YYYY-MM-DDTHH:MM:SS+TZ}", TIMESTAMP)
    text = re.sub(r"\{[^{}\n]+\}", "記入済み", text)
    if legacy:
        first_phase = text.index("## フェーズ1:")
        text = text[:first_phase] + LEGACY_GUIDANCE + text[first_phase:]
    return text


def history_body(text: str) -> str:
    match = re.search(r"(?ms)^## 作業履歴\n(.*?)(?=^## )", text)
    assert match is not None
    return match.group(1)


@pytest.mark.parametrize("legacy", [False, True], ids=["template", "legacy-guidance"])
def test_template_shapes_pass_transitions_and_lint(tmp_path: Path, legacy: bool) -> None:
    steering = tmp_path / ".steering" / "20260728-template"
    steering.mkdir(parents=True)
    (steering / "requirements.md").write_text(
        "# 要求内容\n\n- **関連Issue**: https://github.com/example/repo/issues/1\n",
        encoding="utf-8",
    )
    (steering / "design.md").write_text("# 設計書\n", encoding="utf-8")
    target = steering / "tasklist.md"

    text = filled_template(legacy=legacy)
    target.write_text(text, encoding="utf-8")
    assert lint_mod.lint(tmp_path) == []

    paused = state_mod.pause_text(
        text,
        harness="Codex",
        completed_scope="セットアップまで",
        uncommitted_changes="なし",
        resume_at="plan_agent.py",
        reason="今回の学習範囲を終了",
        timestamp=TIMESTAMP,
    )
    # 中断記録は作業履歴の中に入り、後ろの節(旧い形の説明の節・`---`)に紛れない
    assert "### 中断記録:" in history_body(paused)
    assert "---" not in history_body(paused)
    target.write_text(paused, encoding="utf-8")
    assert lint_mod.lint(tmp_path) == []

    resumed = state_mod.resume_text(
        paused, harness="Codex", resume_at="フェーズ1", reason="再開", timestamp=TIMESTAMP
    )
    assert "### 再開記録:" in history_body(resumed)
    finished = state_mod.finish_text(
        resumed.replace("- [ ]", "- [x]"), harness="Codex", timestamp=TIMESTAMP
    )
    assert state_mod.parse_task_state(finished).value == "complete"
    target.write_text(finished, encoding="utf-8")
    assert lint_mod.lint(tmp_path, completion_target=steering) == []
