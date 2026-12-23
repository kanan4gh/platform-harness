"""Tests for the single-entry local quality gate."""

from __future__ import annotations

import importlib.util
import os
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest

SCRIPT_PATH = Path(__file__).parents[2] / "scripts" / "local_quality_gate.py"


def load_module() -> ModuleType:
    spec = importlib.util.spec_from_file_location("local_quality_gate", SCRIPT_PATH)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


gate = load_module()


def project_root(tmp_path: Path) -> Path:
    (tmp_path / "pyproject.toml").write_text("[project]\nname='test'\n", encoding="utf-8")
    scripts = tmp_path / "scripts"
    scripts.mkdir()
    (scripts / "steering_lint.py").write_text("", encoding="utf-8")
    return tmp_path


def test_run_gate_runs_all_commands_in_order(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = project_root(tmp_path)
    monkeypatch.setattr(gate.shutil, "which", lambda _name: "/usr/bin/uv")
    calls: list[tuple[tuple[str, ...], Path, bool, bool]] = []

    def runner(
        argv: tuple[str, ...], *, cwd: Path, check: bool, shell: bool
    ) -> subprocess.CompletedProcess[bytes]:
        calls.append((argv, cwd, check, shell))
        return subprocess.CompletedProcess(argv, 0)

    assert gate.run_gate(root, runner=runner) == 0
    assert [call[0] for call in calls] == [command.argv for command in gate.COMMANDS]
    assert all(call[1:] == (root, False, False) for call in calls)


def test_run_gate_stops_after_first_failure(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = project_root(tmp_path)
    monkeypatch.setattr(gate.shutil, "which", lambda _name: "/usr/bin/uv")
    calls: list[tuple[str, ...]] = []

    def runner(argv: tuple[str, ...], **_kwargs: Any) -> subprocess.CompletedProcess[bytes]:
        calls.append(argv)
        return subprocess.CompletedProcess(argv, 7 if len(calls) == 2 else 0)

    assert gate.run_gate(root, runner=runner) == 7
    assert calls == [gate.COMMANDS[0].argv, gate.COMMANDS[1].argv]


def test_run_gate_does_not_start_process_when_uv_is_missing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = project_root(tmp_path)
    monkeypatch.setattr(gate.shutil, "which", lambda _name: None)
    called = False

    def runner(*_args: Any, **_kwargs: Any) -> subprocess.CompletedProcess[bytes]:
        nonlocal called
        called = True
        raise AssertionError("runner must not be called")

    assert gate.run_gate(root, runner=runner) == 1
    assert called is False


def test_run_gate_rejects_invalid_project_root(tmp_path: Path) -> None:
    assert gate.run_gate(tmp_path) == 1


def test_run_gate_returns_one_when_runner_raises(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = project_root(tmp_path)
    monkeypatch.setattr(gate.shutil, "which", lambda _name: "/usr/bin/uv")

    def runner(*_args: Any, **_kwargs: Any) -> subprocess.CompletedProcess[bytes]:
        raise OSError("cannot execute")

    assert gate.run_gate(root, runner=runner) == 1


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


def test_commands_for_appends_explicit_completion_target_once() -> None:
    commands = gate.commands_for("20260728-explicit")
    steering_commands = [
        command for command in commands if "scripts/steering_lint.py" in command.argv
    ]
    assert len(steering_commands) == 1
    assert steering_commands[0].argv[-3:] == (
        "--require-complete",
        "20260728-explicit",
        "--include-changed",
    )
    assert len(commands) == len(gate.COMMANDS)


def test_commands_for_passes_custom_base_to_steering_lint() -> None:
    commands = gate.commands_for("20260728-explicit", "refs/heads/trunk")
    steering_commands = [command for command in commands if command.name == "steering lint"]
    assert len(steering_commands) == 1
    assert steering_commands[0].argv[-1] == "--base=refs/heads/trunk"


def test_command_list_runs_harness_checksum_lint_once_without_steering_target() -> None:
    for commands in (gate.COMMANDS, gate.commands_for("20260728-explicit")):
        checksum_commands = [
            command
            for command in commands
            if "scripts/harness_checksum_lint.py" in command.argv
        ]
        assert len(checksum_commands) == 1
        assert checksum_commands[0].argv[-1] == "scripts/harness_checksum_lint.py"


REAL_STEERING_LINT = SCRIPT_PATH.parent / "steering_lint.py"


def zero_dated_steering_project(tmp_path: Path) -> Path:
    """日付付きのステアリングが0件(example/だけ)で、実物のsteering lintを置いた状態。"""
    root = project_root(tmp_path)
    (root / "scripts" / "steering_lint.py").write_text(
        REAL_STEERING_LINT.read_text(encoding="utf-8"), encoding="utf-8"
    )
    example = root / ".steering" / "example"
    example.mkdir(parents=True)
    (example / "tasklist.md").write_text("# タスクリスト\n\n- [ ] 例\n", encoding="utf-8")
    return root


def real_steering_lint_runner(
    outputs: list[str],
) -> Callable[..., subprocess.CompletedProcess[bytes]]:
    """steering lintだけ実物を実行し、他のコマンドは成功を返すrunner。"""

    def runner(
        argv: tuple[str, ...], *, cwd: Path, check: bool, shell: bool
    ) -> subprocess.CompletedProcess[bytes]:
        if "scripts/steering_lint.py" not in argv:
            return subprocess.CompletedProcess(argv, 0)
        script_index = argv.index("scripts/steering_lint.py")
        result = subprocess.run(
            [sys.executable, *argv[script_index:]],
            cwd=cwd,
            check=check,
            shell=shell,
            capture_output=True,
            text=True,
        )
        outputs.append(result.stdout + result.stderr)
        return subprocess.CompletedProcess(argv, result.returncode)

    return runner


def test_run_gate_passes_with_real_steering_lint_without_dated_steering(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = zero_dated_steering_project(tmp_path)
    monkeypatch.setattr(gate.shutil, "which", lambda _name: "/usr/bin/uv")
    outputs: list[str] = []
    assert gate.run_gate(root, runner=real_steering_lint_runner(outputs)) == 0
    assert outputs == ["steering lint: 完了検査をスキップしました（日付付きのステアリングが0件）\n"]


def test_run_gate_fails_for_missing_explicit_steering_without_dated_steering(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = zero_dated_steering_project(tmp_path)
    monkeypatch.setattr(gate.shutil, "which", lambda _name: "/usr/bin/uv")
    outputs: list[str] = []
    commands = gate.commands_for("20260728-missing")
    assert gate.run_gate(root, commands=commands, runner=real_steering_lint_runner(outputs)) == 2
    assert len(outputs) == 1
    assert "見つかりません" in outputs[0]


def test_run_gate_checks_untracked_fixture_in_initial_distribution_repository(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = zero_dated_steering_project(tmp_path)
    monkeypatch.setenv("GIT_DIR", str(tmp_path / "different-repository"))
    env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
    env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
    for args in (("init", "-b", "distribution-check"), ("add", "."), ("commit", "-m", "initial")):
        subprocess.run(
            ["git", "-c", "user.name=Test", "-c", "user.email=test@example.org",
             "-c", "commit.gpgsign=false", *args],
            cwd=root,
            env=env,
            capture_output=True,
            check=True,
        )
    fixture = root / ".steering" / "20260728-fixture"
    fixture.mkdir()
    (fixture / "requirements.md").write_text(
        "https://github.com/test/repo/issues/1\n", encoding="utf-8"
    )
    (fixture / "design.md").write_text("# 設計書\n", encoding="utf-8")
    (fixture / "tasklist.md").write_text(
        "# タスクリスト\n\n- [x] 確認\n\n## 実装後の振り返り\n\n- 確認完了\n",
        encoding="utf-8",
    )
    monkeypatch.setattr(gate.shutil, "which", lambda _name: "/usr/bin/uv")
    outputs: list[str] = []
    commands = gate.commands_for(fixture.name)
    assert gate.run_gate(root, commands=commands, runner=real_steering_lint_runner(outputs)) == 0
    assert outputs == [""]
    assert not (tmp_path / "different-repository").exists()


def test_main_rejects_too_many_arguments(capsys: pytest.CaptureFixture[str]) -> None:
    assert gate.main(["one", "two"]) == 2
    assert "usage:" in capsys.readouterr().err


def git(root: Path, *args: str) -> str:
    env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
    env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1", GIT_OPTIONAL_LOCKS="0")
    return subprocess.run(
        ["git", "-c", "user.name=Test", "-c", "user.email=test@example.org",
         "-c", "commit.gpgsign=false", "-c", f"core.hooksPath={os.devnull}", *args],
        cwd=root,
        env=env,
        capture_output=True,
        check=True,
        text=True,
    ).stdout.strip()


@pytest.fixture
def git_project(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setattr(gate.shutil, "which", lambda _name: "/usr/bin/uv")
    root = tmp_path / "repo"
    root.mkdir()
    project_root(root)
    git(root, "init", "-b", "main")
    return root


def passed(argv: tuple[str, ...], **_kwargs: Any) -> subprocess.CompletedProcess[bytes]:
    return subprocess.CompletedProcess(argv, 0)


def commit_all(root: Path) -> str:
    git(root, "add", "-A")
    git(root, "commit", "-m", "fixture")
    return git(root, "rev-parse", "HEAD^{tree}")


def logged_tree(output: str, prefix: str = "checked worktree tree") -> str:
    label = f"local quality gate: {prefix}: "
    return next(line.removeprefix(label) for line in output.splitlines() if line.startswith(label))


def test_worktree_tree_matches_commit_without_touching_repository(
    git_project: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = git_project
    (root / ".gitignore").write_text("*.ignored\n")
    tracked = root / "tracked.ignored"
    tracked.write_text("forced")
    git(root, "add", "-f", tracked.name)
    unstaged = root / "edited-again"
    deleted = root / "deleted"
    staged = root / "staged"
    for path in (unstaged, deleted, staged):
        path.write_text("initial")
    commit_all(root)

    unstaged.write_text("staged snapshot")
    staged.write_text("staged only")
    git(root, "add", unstaged.name, staged.name)
    unstaged.write_text("working copy wins")
    deleted.unlink()
    tracked.write_text("modified forced file")
    (root / "untracked").write_text("new")
    index = Path(git(root, "rev-parse", "--path-format=absolute", "--git-path", "index"))
    before_index = index.read_bytes()
    before_status = git(root, "status", "--porcelain", "-uall")
    before_objects = git(root, "count-objects", "-v")
    before_refs = git(root, "show-ref", "--head")
    before_contents = {p: p.read_bytes() for p in (unstaged, staged, tracked, root / "untracked")}
    scratch = tmp_path / "scratch"
    scratch.mkdir()
    monkeypatch.setattr(gate.tempfile, "gettempdir", lambda: str(scratch))

    assert gate.run_gate(root, runner=passed) == 0
    first = logged_tree(capsys.readouterr().out)
    (root / "untracked.ignored").write_text("ignored contents")
    assert gate.run_gate(root, runner=passed) == 0
    output = capsys.readouterr().out
    assert logged_tree(output) == logged_tree(output, "starting worktree tree") == first
    assert output.splitlines()[-1].endswith(first)
    assert f"HEAD commit: {git(root, 'rev-parse', 'HEAD')}" in output
    assert index.read_bytes() == before_index
    assert git(root, "status", "--porcelain", "-uall") == before_status
    assert git(root, "count-objects", "-v") == before_objects
    assert git(root, "show-ref", "--head") == before_refs
    assert {p: p.read_bytes() for p in before_contents} == before_contents
    assert not deleted.exists()
    assert not list(scratch.iterdir())
    assert commit_all(root) == first


def test_worktree_tree_before_first_commit(
    git_project: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert not (git_project / ".git" / "index").exists()
    assert gate.run_gate(git_project, runner=passed) == 0
    output = capsys.readouterr().out
    assert "HEAD commit: none (before first commit)" in output
    assert not (git_project / ".git" / "index").exists()
    assert logged_tree(output) == commit_all(git_project)


def test_worktree_tree_in_linked_worktree(
    git_project: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    commit_all(git_project)
    worktree = tmp_path / "linked worktree"
    git(git_project, "worktree", "add", "-b", "linked", str(worktree))
    (worktree / "staged").touch()
    git(worktree, "add", "staged")
    (worktree / "untracked").touch()
    assert (worktree / ".git").is_file()
    assert gate.run_gate(worktree, runner=passed) == 0
    assert logged_tree(capsys.readouterr().out) == commit_all(worktree)


def test_worktree_tree_does_not_freshen_split_index(
    git_project: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = git_project
    commit_all(root)
    git(root, "config", "core.splitIndex", "true")
    git(root, "update-index", "--split-index")
    shared_indexes = list((root / ".git").glob("sharedindex.*"))
    assert shared_indexes
    for path in shared_indexes:
        os.utime(path, (1_700_000_000, 1_700_000_000))
    before = {path: path.stat().st_mtime_ns for path in shared_indexes}
    (root / "working").touch()
    assert gate.run_gate(root, runner=passed) == 0
    assert {p: p.stat().st_mtime_ns for p in (root / ".git").glob("sharedindex.*")} == before
    assert logged_tree(capsys.readouterr().out) == commit_all(root)


def test_worktree_tree_ignores_other_repository_environment(
    git_project: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    root = git_project
    commit_all(root)
    other = tmp_path / "other"
    other.mkdir()
    git(other, "init", "-b", "other")
    (other / "other").write_text("other")
    commit_all(other)
    monkeypatch.setenv("GIT_DIR", str(other / ".git"))
    monkeypatch.setenv("GIT_COMMON_DIR", str(other / ".git"))
    monkeypatch.setenv("GIT_WORK_TREE", str(other))
    monkeypatch.setenv("GIT_INDEX_FILE", str(other / ".git" / "index"))
    monkeypatch.setenv("GIT_OBJECT_DIRECTORY", str(other / ".git" / "objects"))
    trace = root / "trace"
    monkeypatch.setenv("GIT_TRACE", str(trace))
    monkeypatch.setenv("GIT_TRACE2_EVENT", str(trace))
    (root / "working").touch()
    assert gate.run_gate(root, runner=passed) == 0
    assert not trace.exists()
    output = capsys.readouterr().out
    assert f"HEAD commit: {git(root, 'rev-parse', 'HEAD')}" in output
    assert logged_tree(output) == commit_all(root)


@pytest.mark.parametrize("exit_code", [0, 7])
def test_worktree_tree_unavailable_outside_git(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str], exit_code: int,
) -> None:
    root = project_root(tmp_path)
    monkeypatch.setattr(gate.shutil, "which", lambda _name: "/usr/bin/uv")

    def runner(argv: tuple[str, ...], **_kwargs: Any) -> subprocess.CompletedProcess[bytes]:
        return subprocess.CompletedProcess(argv, exit_code)

    assert gate.run_gate(root, runner=runner) == exit_code
    output = capsys.readouterr()
    assert logged_tree(output.out, "starting worktree tree").startswith("unavailable")
    if exit_code == 0:
        assert logged_tree(output.out).startswith("unavailable")
        assert "[6/6] harness checksum lint: passed" in output.out
    else:
        assert "pytest failed (exit 7)" in output.err
        assert "checked worktree tree" not in output.out


def test_worktree_tree_unavailable_without_git(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    root = project_root(tmp_path)
    monkeypatch.setattr(gate.shutil, "which", lambda _name: "/usr/bin/uv")
    monkeypatch.setenv("PATH", str(tmp_path))
    assert gate.run_gate(root, runner=passed) == 0
    assert "unavailable" in logged_tree(capsys.readouterr().out)


def test_worktree_tree_unavailable_without_temporary_storage(
    git_project: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(gate.tempfile, "gettempdir", lambda: str(git_project.parent / "missing"))
    assert gate.run_gate(git_project, runner=passed) == 0
    assert "unavailable" in logged_tree(capsys.readouterr().out)
    assert not (git_project.parent / "missing").exists()


def test_worktree_tree_reports_both_values_when_checks_change_files(
    git_project: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    commit_all(git_project)
    before = git(git_project, "rev-parse", "HEAD^{tree}")
    changed = git_project / "generated"

    def runner(argv: tuple[str, ...], **kwargs: Any) -> subprocess.CompletedProcess[bytes]:
        if argv == gate.COMMANDS[-1].argv:
            changed.touch()
        return passed(argv, **kwargs)

    assert gate.run_gate(git_project, runner=runner) == 0
    output = capsys.readouterr().out
    after = commit_all(git_project)
    assert before != after
    assert f"worktree tree changed during checks (start: {before}; end: {after})" in output


def test_worktree_tree_does_not_run_external_filter_and_cleans_up(
    git_project: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    root = git_project
    commit_all(root)
    git(root, "config", "filter.fixture.clean", "touch marker && cat")
    (root / ".gitattributes").write_text("*.filtered filter=fixture\n")
    (root / "file.filtered").write_text("contents")
    scratch = tmp_path / "scratch"
    scratch.mkdir()
    monkeypatch.setattr(gate.tempfile, "gettempdir", lambda: str(scratch))

    assert gate.run_gate(root, runner=passed) == 0
    assert "external Git clean/process filter configured: 'fixture'" in capsys.readouterr().out
    assert not (root / "marker").exists()
    assert not list(scratch.iterdir())


def test_worktree_tree_does_not_run_post_index_change_hook(
    git_project: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = git_project
    commit_all(root)
    hooks = root / ".git" / "hooks"
    hook = hooks / "post-index-change"
    hook.write_text("#!/bin/sh\ntouch hook-ran\n")
    hook.chmod(0o755)
    (root / "changed").touch()

    assert gate.run_gate(root, runner=passed) == 0
    assert not (root / "hook-ran").exists()
    assert logged_tree(capsys.readouterr().out) == commit_all(root)


def test_worktree_tree_reports_unresolvable_head(
    git_project: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    reference = git_project / ".git" / "refs" / "heads" / "main"
    reference.write_text("a" * 40 + "\n")
    assert gate.run_gate(git_project, runner=passed) == 0
    output = capsys.readouterr().out
    assert "HEAD commit: unavailable" in output
    assert "before first commit" not in output
