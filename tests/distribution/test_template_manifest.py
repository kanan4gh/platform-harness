"""配布の一覧(distribution/template-manifest.json)とリポジトリの実物の契約。

配布物の生成の動きを確かめる単体テストは scripts/tests/ にある。
"""

from __future__ import annotations

import importlib
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).parents[2]
MANIFEST = ROOT / "distribution" / "template-manifest.json"
SCRIPTS = str(ROOT / "scripts")
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)

builder = importlib.import_module("build_template_distribution")


def git(repository: Path, *args: str) -> str:
    return subprocess.check_output(("git", "-C", str(repository), *args), text=True).strip()


def test_real_manifest_is_exact_and_keeps_only_example_steering() -> None:
    manifest = builder.load_manifest(MANIFEST)
    steering = [path for path in manifest.include_paths if path.startswith(".steering/")]
    assert steering == [
        ".steering/example/design.md",
        ".steering/example/requirements.md",
        ".steering/example/tasklist.md",
    ]
    assert "docs/derived-projects.md" in manifest.forbidden_paths
    assert "distribution/template-manifest.json" in manifest.forbidden_paths
    assert "docs/procedures/template-distribution.md" in manifest.forbidden_paths
    assert "docs/procedures/harness-acceptance.md" in manifest.forbidden_paths
    assert "docs/procedures/templates/harness-acceptance-record.md" in manifest.forbidden_paths
    assert "scripts/build_template_distribution.py" in manifest.forbidden_paths
    assert "scripts/tests/test_template_distribution.py" in manifest.forbidden_paths
    assert "tests/distribution/test_template_manifest.py" in manifest.forbidden_paths
    assert "docs/ideas/" in manifest.forbidden_prefixes
    assert "tests/procedures/test_approval_gates.py" in manifest.forbidden_paths
    assert "scripts/sync_derived_project.py" in manifest.forbidden_paths
    assert "distribution/tests/test_sync_derived_project.py" in manifest.forbidden_paths


def test_real_manifest_paths_and_transform_preconditions_match_worktree() -> None:
    manifest = builder.load_manifest(MANIFEST)

    for relative in manifest.include_paths:
        assert (ROOT / relative).is_file(), relative
    contents: dict[str, bytes] = {}
    for transformation in manifest.transformations:
        content = contents.get(
            transformation.path, (ROOT / transformation.path).read_bytes()
        )
        contents[transformation.path] = builder._apply_transformation(
            content, transformation
        )


def test_real_manifest_removes_references_to_canonical_only_documents() -> None:
    manifest = builder.load_manifest(MANIFEST)
    contents: dict[str, bytes] = {}
    for transformation in manifest.transformations:
        content = contents.get(
            transformation.path, (ROOT / transformation.path).read_bytes()
        )
        contents[transformation.path] = builder._apply_transformation(
            content, transformation
        )

    for path in (
        "AGENTS.md",
        "CLAUDE.md",
        "docs/procedures/derived-project-rollout.md",
    ):
        output = contents[path].decode("utf-8")
        assert "`docs/ideas/harness-engineering.md`" not in output
        assert "`docs/ideas/harness-swap.md`" not in output
        assert "`docs/derived-projects.md`" not in output
        assert "`docs/procedures/template-distribution.md`" not in output


def test_distributed_files_point_to_the_acceptance_only_as_canonical() -> None:
    """配布しない G3 の手順書を、派生に「読め」と指示する文が残らないようにする。"""
    manifest = builder.load_manifest(MANIFEST)
    lines = [
        (path, line)
        for path in manifest.include_paths
        for line in (ROOT / path).read_text(encoding="utf-8").splitlines()
        if "harness-acceptance" in line
    ]
    assert lines
    assert [item for item in lines if "正典(platform-harness)でだけ当たる" not in item[1]] == []


def test_real_manifest_zones_cover_include_paths() -> None:
    manifest = builder.load_manifest(MANIFEST)

    assert set(manifest.path_zones) == set(manifest.include_paths)
    assert set(manifest.path_zones.values()) == set(builder.ZONE_NAMES)

    assert manifest.path_zones[".gitignore"] == "project"
    assert manifest.path_zones["README.md"] == "project"
    assert manifest.path_zones[".claude/.gitignore"] == "harness"
    assert "docs/derived-deviations.md" not in manifest.path_zones


def test_starter_ignore_rules_are_owned_by_their_directory(tmp_path: Path) -> None:
    git(tmp_path, "init")
    for relative in (".gitignore", ".claude/.gitignore"):
        destination = tmp_path / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes((ROOT / relative).read_bytes())

    expected_sources = {
        ".claude/settings.local.json": ".claude/.gitignore",
        ".claude/hooks/state/session.json": ".claude/.gitignore",
        ".claude/worktrees/demo/AGENTS.md": ".claude/.gitignore",
        ".playwright-mcp/page.png": ".gitignore",
        "src/app/__pycache__/app.cpython-312.pyc": ".gitignore",
    }
    args = ("-c", "core.excludesFile=/dev/null", "check-ignore", "--no-index")
    for path, source in expected_sources.items():
        git(tmp_path, *args, "-q", "--", path)
        assert git(tmp_path, *args, "-v", "--", path).partition(":")[0] == source

    for path in (
        ".claude/examples/settings.local.json",
        ".claude/examples/hooks/state/session.json",
        ".claude/examples/worktrees/demo/AGENTS.md",
        "src/.claude/settings.local.json",
    ):
        result = subprocess.run(
            ("git", "-C", str(tmp_path), *args, "-q", "--", path),
            check=False,
            capture_output=True,
        )
        assert result.returncode == 1, (path, result.stderr)
