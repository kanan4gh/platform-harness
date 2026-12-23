"""Exercise the synchronization contract with local Git fixtures.

Run only before a canonical release or when this test, distribution/template-manifest.json,
scripts/sync_derived_project.py, scripts/build_template_distribution.py, or
scripts/harness_checksum_lint.py changes. Run from the canonical repository root:
uv run pytest distribution/tests/test_sync_derived_project.py
"""

from __future__ import annotations

import hashlib
import importlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[2]
SCRIPT = ROOT / "scripts/sync_derived_project.py"
SOURCE = ".platform-harness-source.json"
RECORD = "docs/derived-deviations.md"
HARNESS = "scripts/owned"
CHECKSUM = "scripts/harness_checksum_lint.py"
PROJECT = "docs/architecture.md"
MIXED = ".devcontainer/postCreate.sh"
MANIFEST = "distribution/template-manifest.json"


def git(root: Path, *args: str) -> str:
    return subprocess.check_output(["git", "-C", str(root), *args], text=True).strip()


def init(root: Path) -> Path:
    root.mkdir()
    git(root, "init", "-q")
    git(root, "config", "user.email", "sync-fixture@example.test")
    git(root, "config", "user.name", "Sync fixture")
    git(root, "config", "core.autocrlf", "false")
    return root


def commit(root: Path) -> str:
    git(root, "add", "-A")
    git(root, "commit", "-qm", "fixture")
    return git(root, "rev-parse", "HEAD")


def put(root: Path, name: str, content: bytes | str | None) -> None:
    file = root / name
    if content is None:
        file.unlink(missing_ok=True)
        return
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_bytes(content.encode() if isinstance(content, str) else content)


def digest(blob: bytes) -> str:
    return hashlib.sha256(blob).hexdigest()


def record(name: str, kind: str = "変更") -> str:
    choice = "Preserve" if kind == "削除" else "Merge manually"
    return f'## 差分の一覧\n| `{name}` | {kind} | 固有 | 理由 | {choice} | #1 |\n'


class Repos:
    def __init__(
        self, root: Path, name: str = HARNESS, *,
        old: str | None = "old\n", new: str | None = "new\n",
        derived: str | None = "old\n", deviation: str = "", zone: str = "harness",
    ) -> None:
        self.root = root
        self.canonical = init(root / "canonical")
        self.distribution = init(root / "distribution")
        self.project = init(root / "project")
        self.name = name
        keep = (ROOT / CHECKSUM).read_bytes()
        bases: dict[str, bytes] = {CHECKSUM: keep}
        sources = []
        for version, contents in enumerate((old, new), 1):
            files = dict(bases)
            if contents is not None:
                files[name] = contents.encode()
            zones: dict[str, dict[str, list[str]]] = {
                key: {"paths": [], "prefixes": []} for key in ("harness", "project", "mixed")
            }
            for path in sorted(files):
                zones[zone if path == name else "harness"]["paths"].append(path)
            manifest = {
                "schema_version": 2, "source_repository": "test/sync",
                "include_paths": sorted(files), "required_paths": [],
                "forbidden_paths": [], "forbidden_prefixes": [], "transformations": [],
                "zones": zones,
            }
            tag = f"v1.0.{version}"
            put(self.canonical, MANIFEST, json.dumps(manifest))
            put(self.canonical, "version", tag)
            source = commit(self.canonical)
            git(self.canonical, "tag", tag)
            meta = {
                "manifest_version": 2, "source_repository": "test/sync",
                "source_commit": source, "source_tag": tag,
                "harness_checksums": {"algorithm": "sha256", "files": {
                    path: digest(files[path]) for path in zones["harness"]["paths"]
                }},
            }
            files[SOURCE] = json.dumps(meta).encode()
            (self.distribution / name).unlink(missing_ok=True)
            for path, value in files.items():
                put(self.distribution, path, value)
            sources.append(commit(self.distribution))
            if version == 1:
                self.old_meta = files[SOURCE]
                for path, value in files.items():
                    put(self.project, path, value)
        self.old, self.new = sources
        put(self.project, name, derived)
        if deviation:
            put(self.project, RECORD, deviation)
        commit(self.project)

    def args(self) -> list[str]:
        return [str(self.project), str(self.distribution), str(self.canonical), self.old, self.new]

    def cli(
        self, action: str, *args: str, script: Path = SCRIPT,
    ) -> subprocess.CompletedProcess[str]:
        return subprocess.run([sys.executable, str(script), action, *args], cwd=self.root,
                              capture_output=True, text=True)

    def plan(self, script: Path = SCRIPT) -> tuple[Path, dict]:
        result = self.cli("plan", *self.args(), script=script)
        assert result.returncode == 0, result.stderr
        path = self.root / "plan.json"
        path.write_text(result.stdout)
        return path, json.loads(result.stdout)

    def apply(
        self, path: Path, *args: str, script: Path = SCRIPT,
    ) -> subprocess.CompletedProcess[str]:
        return self.cli("apply", *self.args(), "--plan", str(path), *args, script=script)


@pytest.mark.parametrize(
    ("zone", "old", "new", "ours", "kind", "action"),
    [
        ("harness", "old", "new", "ours", "変更", "decide"),
        ("harness", "old", "old", "ours", "変更", "keep"),
        ("harness", "old", "old", "ours", "", "decide"),
        ("harness", "old", "new", None, "削除", "decide"),
        ("harness", "old", None, "old", "", "delete"),
        ("harness", "old", None, "ours", "", "decide"),
        ("harness", None, "new", "ours", "", "decide"),
        ("mixed", "old", "new", "old", "", "replace"),
        ("mixed", "old", "new", "ours", "", "decide"),
        ("project", "old", "new", "old", "", "keep"),
        ("project", "old", "new", "ours", "", "keep"),
        ("project", "old", "new", None, "", "add"),
        ("project", "old", "new", None, "削除", "decide"),
    ],
)
def test_classification(tmp_path, zone, old, new, ours, kind, action):
    repo = Repos(tmp_path, {"harness": HARNESS, "project": PROJECT, "mixed": MIXED}[zone],
                 old=old, new=new, derived=ours, zone=zone,
                 deviation=record({"harness": HARNESS, "project": PROJECT, "mixed": MIXED}[zone],
                                  kind) if kind else "")
    path, plan = repo.plan()
    row = plan["files"][repo.name]
    assert row["action"] == action
    if zone == "project" and action == "keep":
        assert "派生の版を残した。配布側に変更あり" in row["notice"]
        output = repo.cli("summary", "--plan", str(path)).stdout
        assert "派生の版を残した。配布側に変更あり" in output
        assert "-old" in output and "+new" in output
    result = repo.apply(path)
    target = repo.project / repo.name
    if action == "decide":
        assert result.returncode != 0
        assert git(repo.project, "status", "--porcelain") == ""
        assert (repo.project / SOURCE).read_bytes() == repo.old_meta
    else:
        assert result.returncode == 0, result.stderr
        expected = ours if action == "keep" else new
        assert (target.read_text() if target.exists() else None) == expected


@pytest.mark.parametrize("name", [".gitignore", "README.md", PROJECT])
def test_preserve_notice_mentions_distribution_diff(tmp_path, name):
    repo = Repos(tmp_path, name, zone="project")
    path, plan = repo.plan()
    assert "派生の版を残した。配布側に変更あり" in plan["files"][name]["notice"]
    assert "-old" in plan["files"][name]["distribution_diff"]
    report = repo.cli("summary", "--plan", str(path)).stdout
    assert f"`{name}`" in report and "-old" in report and "+new" in report


def test_sealed_decision_and_checksum_share_deviation_targets(tmp_path):
    target_record = record("scripts/").replace("`scripts/`", "`scripts/` の設定")
    target_record = target_record.replace("固有", r"固有 A \| B")
    target_record += "| `../outside` | invalid | --- | --- | --- | #2 |\n"
    repo = Repos(tmp_path, derived="ours", deviation=target_record)
    plan_path, plan = repo.plan()
    assert plan["files"][HARNESS]["deviation"] == "変更"
    assert plan["files"][CHECKSUM]["deviation"] == "変更"
    draft_path = tmp_path / "draft.json"
    decisions_path = tmp_path / "decisions.json"
    template = repo.cli("decisions-template", "--plan", str(plan_path))
    draft = json.loads(template.stdout)
    assert set(draft["choices"]) == {HARNESS}
    draft["choices"][HARNESS] = {"take": "merged", "file": "merge.txt"}
    put(tmp_path, "merge.txt", "merged")
    draft_path.write_text(json.dumps(draft))
    sealed = repo.cli("seal-decisions", "--plan", str(plan_path), "--draft", str(draft_path))
    assert sealed.returncode == 0, sealed.stderr
    decisions_path.write_text(sealed.stdout)
    put(tmp_path, "merge.txt", "changed")
    assert "decision input changed" in repo.apply(
        plan_path, "--decisions", str(decisions_path),
    ).stderr
    assert git(repo.project, "status", "--porcelain") == ""
    put(tmp_path, "merge.txt", "merged")
    bad = json.loads(sealed.stdout)
    bad["plan_sha256"] = "another plan"
    decisions_path.write_text(json.dumps(bad))
    assert "another plan" in repo.apply(plan_path, "--decisions", str(decisions_path)).stderr
    decisions_path.write_text(sealed.stdout)
    result = repo.apply(plan_path, "--decisions", str(decisions_path))
    assert result.returncode == 0, result.stderr
    assert (repo.project / HARNESS).read_text() == "merged"
    assert (repo.project / SOURCE).read_bytes() != repo.old_meta
    lint = subprocess.run([sys.executable, CHECKSUM], cwd=repo.project,
                          capture_output=True, text=True)
    assert lint.returncode == 0, lint.stderr
    assert f"除外(docs/derived-deviations.md に記録あり): {HARNESS}" in lint.stdout
    assert "../outside" not in lint.stdout


@pytest.mark.parametrize("change", ["untracked", "staged", "unstaged", "unrelated-commit", "clone"])
def test_plan_survives_unrelated_changes(tmp_path, change):
    repo = Repos(tmp_path)
    steering = ".steering/20261224-update/requirements.md"
    if change == "unstaged":
        put(repo.project, steering, "original")
        commit(repo.project)
    plan_path, _ = repo.plan()
    if change == "clone":
        copy = tmp_path / "copy"
        git(repo.project, "clone", "--no-hardlinks", ".", str(copy))
        repo.project = copy
        os.chmod(copy / SOURCE, 0o600)
        os.chmod(copy / HARNESS, 0o600)
    elif change == "unrelated-commit":
        put(repo.project, "src/unrelated", "new")
        commit(repo.project)
    else:
        put(repo.project, steering, "approval")
        if change == "staged":
            git(repo.project, "add", steering)
    result = repo.apply(plan_path)
    assert result.returncode == 0, result.stderr


@pytest.mark.parametrize(
    ("change", "error"), [
        ("managed", "stale"), ("record", "stale"), ("source", "source record"),
        ("dirty", "dirty worktree"), ("ignored", "overlaps sync"), ("symlink", "symlink"),
        ("ignore-missing", "would be ignored"), ("flags", "Git index flags"),
        ("steering-symlink", "symlink"), ("gitlink", "Git submodule"),
        ("parent-symlink", "symlink"), ("tag", "source commit mismatch"),
        ("distribution", "stale"), ("git-operation", "Git operation active"),
    ],
)
def test_apply_stops_before_writing(tmp_path, change, error):
    adding_cases = {"ignore-missing", "ignored", "parent-symlink", "gitlink"}
    name = "future/new" if change in adding_cases else HARNESS
    adding = name != HARNESS
    repo = Repos(tmp_path, name, old=None if adding else "old", derived=None if adding else "old")
    if change in {"ignore-missing", "ignored"}:
        put(repo.project, ".git/info/exclude", "future/\n")
    path, _ = repo.plan()
    outside = tmp_path / "outside"
    outside.mkdir()
    put(outside, "new", "untouched")
    if change == "managed":
        put(repo.project, HARNESS, "changed")
        commit(repo.project)
    elif change == "record":
        put(repo.project, RECORD, record(HARNESS))
        commit(repo.project)
    elif change == "source":
        put(repo.project, SOURCE, "changed")
        commit(repo.project)
    elif change == "dirty":
        put(repo.project, "other", "untracked")
    elif change == "ignored":
        put(repo.project, name, "ignored")
    elif change == "ignore-missing":
        assert not (repo.project / name).exists()
    elif change == "flags":
        git(repo.project, "update-index", "--assume-unchanged", HARNESS)
    elif change == "steering-symlink":
        link = repo.project / ".steering/20261224-sync/note"
        link.parent.mkdir(parents=True)
        link.symlink_to(outside / "new")
    elif change == "gitlink":
        git(repo.project, "clone", "--no-hardlinks", ".", "future")
        git(repo.project, "update-index", "--add", "--cacheinfo",
            "160000", git(repo.project, "rev-parse", "HEAD"), "future")
        git(repo.project, "commit", "-qm", "add fixture gitlink")
    elif change in {"symlink", "parent-symlink"}:
        if change == "symlink":
            put(repo.project, name, None)
        target = repo.project / (name if change == "symlink" else "future")
        target.symlink_to(outside if change == "parent-symlink" else outside / "new")
        commit(repo.project)
    elif change == "tag":
        git(repo.canonical, "tag", "-f", "v1.0.1")
    elif change == "distribution":
        git(repo.distribution, "commit", "--allow-empty", "-qm", "republication")
        repo.new = git(repo.distribution, "rev-parse", "HEAD")
    else:
        put(repo.project, ".git/MERGE_HEAD", git(repo.project, "rev-parse", "HEAD"))
    before = git(repo.project, "status", "--porcelain")
    before_source = (repo.project / SOURCE).read_bytes()
    result = repo.apply(path)
    assert result.returncode != 0
    assert error in result.stderr
    assert (outside / "new").read_text() == "untouched"
    assert (repo.project / SOURCE).read_bytes() == before_source
    assert git(repo.project, "status", "--porcelain") == before


@pytest.mark.parametrize(
    "name", [SCRIPT.name, "build_template_distribution.py", Path(CHECKSUM).name],
)
def test_each_canonical_script_is_pinned(tmp_path, name):
    repo = Repos(tmp_path)
    tools = tmp_path / "tools"
    tools.mkdir()
    for filename in (SCRIPT.name, "build_template_distribution.py", Path(CHECKSUM).name):
        shutil.copyfile(SCRIPT.parent / filename, tools / filename)
    script = tools / SCRIPT.name
    path, data = repo.plan(script)
    assert data["tools"][name] == digest((tools / name).read_bytes())
    with (tools / name).open("ab") as stream:
        stream.write(b"\n# updated after review\n")
    result = repo.apply(path, script=script)
    assert "sync tool or shared reader changed" in result.stderr
    assert git(repo.project, "status", "--porcelain") == ""


def test_unknown_zone_is_rejected(tmp_path):
    repo = Repos(tmp_path)
    manifest_path = repo.canonical / MANIFEST
    manifest = json.loads(manifest_path.read_bytes())
    manifest["zones"]["harness"]["paths"].remove(HARNESS)
    put(repo.canonical, MANIFEST, json.dumps(manifest))
    canonical = commit(repo.canonical)
    git(repo.canonical, "tag", "-f", "v1.0.2")
    meta_path = repo.distribution / SOURCE
    meta = json.loads(meta_path.read_bytes())
    meta["source_commit"] = canonical
    put(repo.distribution, SOURCE, json.dumps(meta))
    repo.new = commit(repo.distribution)
    result = repo.cli("plan", *repo.args())
    assert "included paths have no zone" in result.stderr
    assert git(repo.project, "status", "--porcelain") == ""


def test_path_escape_is_rejected_independently_of_checksums(tmp_path):
    # A perfectly valid distribution gets through checksum validation. An outward path in an
    # otherwise valid merge choice is then rejected by the path checker itself.
    outside = tmp_path / "outside.txt"
    outside.write_text("untouched")
    choices = tmp_path / "choices"
    choices.mkdir()
    sub = tmp_path / "case"
    sub.mkdir()
    repo = Repos(sub, derived="ours")
    plan_path, _ = repo.plan()
    draft_path = choices / "draft.json"
    draft = json.loads(repo.cli("decisions-template", "--plan", str(plan_path)).stdout)
    draft["choices"][HARNESS] = {"take": "merged", "file": "../outside.txt"}
    draft_path.write_text(json.dumps(draft))
    sealed = repo.cli("seal-decisions", "--plan", str(plan_path), "--draft", str(draft_path))
    assert "unsafe path" in sealed.stderr
    draft["choices"][HARNESS]["sha256"] = digest(outside.read_bytes())
    draft_path.write_text(json.dumps(draft))
    assert "unsafe path" in repo.apply(plan_path, "--decisions", str(draft_path)).stderr
    assert outside.read_text() == "untouched"
    assert git(repo.project, "status", "--porcelain") == ""


@pytest.mark.parametrize("stop_at", ["b-add/deep/file", SOURCE])
def test_install_failure_rolls_back_bytes_mode_dirs_and_provenance(tmp_path, monkeypatch, stop_at):
    monkeypatch.syspath_prepend(str(SCRIPT.parent))
    sync = importlib.import_module("sync_derived_project")
    before = {
        "a-existing": sync.Entry(0o755, b"old"),
        "b-add/deep/file": None,
        "c-delete": sync.Entry(0o644, b"keep on failure"),
        SOURCE: sync.Entry(0o644, b"old provenance"),
    }
    for path, entry in before.items():
        if entry:
            put(tmp_path, path, entry.content)
            os.chmod(tmp_path / path, entry.mode)
    install = sync.install
    events = []

    def fail_once(root, path, entry, created):
        inject = path == stop_at and path not in events
        events.append(path)
        install(root, path, entry, created)
        if inject:
            raise OSError("injected write failure")

    git(tmp_path, "init", "-q")
    git(tmp_path, "add", "-A")
    before_index = (tmp_path / ".git/index").read_bytes()
    monkeypatch.setattr(sync, "install", fail_once)
    with pytest.raises(ValueError, match="rolled back.*injected"):
        sync.apply(tmp_path, before, {
            "a-existing": sync.Entry(0o644, b"new"),
            "b-add/deep/file": sync.Entry(0o644, b"new"),
            "c-delete": None,
            SOURCE: sync.Entry(0o644, b"new provenance"),
        })
    assert not (tmp_path / "b-add").exists()
    assert {name: sync.actual(tmp_path, name) for name in before} == before
    assert (tmp_path / ".git/index").read_bytes() == before_index


def test_one_missing_choice_leaves_every_path_untouched(tmp_path):
    repo = Repos(tmp_path, derived="derived")
    lint = repo.project / CHECKSUM
    lint.write_bytes(lint.read_bytes() + b"\n# local edit\n")
    commit(repo.project)
    approved, data = repo.plan()
    assert {name for name, row in data["files"].items() if row["action"] == "decide"} == {
        HARNESS, CHECKSUM,
    }
    result = repo.cli("decisions-template", "--plan", str(approved))
    partial = json.loads(result.stdout)
    partial["choices"] = {HARNESS: {"take": "distribution"}}
    decisions = tmp_path / "partial.json"
    decisions.write_text(json.dumps(partial))
    result = repo.apply(approved, "--decisions", str(decisions))
    assert f"missing decisions: ['{CHECKSUM}']" in result.stderr
    assert git(repo.project, "status", "--porcelain") == ""
    assert (repo.project / SOURCE).read_bytes() == repo.old_meta


def test_plan_reads_without_external_git_filters_or_index_writes(tmp_path):
    repo = Repos(tmp_path)
    marker = tmp_path / "external-filter-called"
    put(repo.project, ".gitattributes", f"{HARNESS} filter=fixture\n")
    head = commit(repo.project)
    put(tmp_path, "filter.sh", f'touch "{marker}"\ncat\n')
    git(repo.project, "config", "filter.fixture.clean", f'sh "{tmp_path / "filter.sh"}"')
    # Force Git to inspect the working bytes instead of relying on the stat cache.
    os.utime(repo.project / HARNESS, (1, 1))
    index = repo.project / ".git/index"
    before = index.read_bytes(), index.stat().st_mtime_ns
    approved, _ = repo.plan()
    assert not marker.exists()
    result = repo.apply(approved)
    assert result.returncode == 0, result.stderr
    assert not marker.exists()
    assert index.read_bytes() == before[0]
    assert index.stat().st_mtime_ns == before[1]
    assert git(repo.project, "rev-parse", "HEAD") == head


def test_workflow_exclusion_survives_rename(tmp_path, monkeypatch):
    monkeypatch.syspath_prepend(str(SCRIPT.parent))
    sync = importlib.import_module("sync_derived_project")
    incoming = sync.Distribution(
        "", "", "", "", "", {sync.NEW_WORKFLOW: "harness"},
        {sync.NEW_WORKFLOW: sync.Entry(0o644, b"workflow")},
    )
    data = {
        "files": {
            sync.OLD_WORKFLOW: {"action": "decide", "deviation": "削除"},
            sync.NEW_WORKFLOW: {"action": "decide", "deviation": None},
        },
        "workflow_renamed": True,
        "ignored_destinations": [],
    }
    before = {
        sync.OLD_WORKFLOW: None, sync.NEW_WORKFLOW: None,
        RECORD: sync.Entry(0o644, record(sync.OLD_WORKFLOW, "削除").encode()),
    }
    decisions = {
        "plan_sha256": sync.plan_id(data),
        "choices": {sync.OLD_WORKFLOW: {"take": "derived"},
                    sync.NEW_WORKFLOW: {"take": "distribution"}},
    }
    with pytest.raises(ValueError, match="excluded workflow would return"):
        sync.resolve(data, before, incoming, decisions, tmp_path)
    decisions["choices"][sync.NEW_WORKFLOW]["take"] = "derived"
    updated = record(sync.NEW_WORKFLOW, "削除")
    put(tmp_path, "record.md", updated)
    decisions["deviations"] = {"file": "record.md", "sha256": digest(updated.encode())}
    assert sync.resolve(data, before, incoming, decisions, tmp_path) == {
        RECORD: sync.Entry(0o644, updated.encode())
    }


def test_project_deletion_record_cannot_describe_present_file(tmp_path, monkeypatch):
    monkeypatch.syspath_prepend(str(SCRIPT.parent))
    sync = importlib.import_module("sync_derived_project")
    entry = sync.Entry(0o644, b"present")
    incoming = sync.Distribution("", "", "", "", "", {PROJECT: "project"}, {PROJECT: entry})
    data = {
        "files": {PROJECT: {"action": "keep", "deviation": None}},
        "workflow_renamed": False, "ignored_destinations": [],
    }
    deletion = record(PROJECT, "削除")
    put(tmp_path, "record.md", deletion)
    decisions = {"plan_sha256": sync.plan_id(data), "choices": {},
                 "deviations": {"file": "record.md", "sha256": digest(deletion.encode())}}
    with pytest.raises(ValueError, match="recorded deletion would exist"):
        sync.resolve(data, {PROJECT: entry, RECORD: None}, incoming, decisions, tmp_path)


def test_line_endings_are_visible_in_preserved_diff(monkeypatch):
    monkeypatch.syspath_prepend(str(SCRIPT.parent))
    sync = importlib.import_module("sync_derived_project")
    old = sync.Entry(0o644, b"ours\n")
    assert "No newline at end of file" in sync.diff("README.md", old,
                                                   sync.Entry(0o644, b"ours"), "distribution")
    assert "CRLF" in sync.diff("README.md", old, sync.Entry(0o644, b"ours\r\n"), "distribution")


def test_python_configuration_checks_preserve_harness_include_paths(monkeypatch):
    monkeypatch.syspath_prepend(str(SCRIPT.parent))
    sync = importlib.import_module("sync_derived_project")
    old = sync.Entry(0o644, b'[tool.basedpyright]\ninclude = ["scripts", "tests"]\n')
    reduced = sync.Entry(0o644, b'[tool.basedpyright]\ninclude = ["src"]\n')
    expanded = sync.Entry(0o644, b'[tool.basedpyright]\ninclude = ["scripts", "tests", "src"]\n')
    assert not sync.product_fields_only(old, reduced)
    assert sync.product_fields_only(old, expanded)
    for path in sync.PYTHON_FILES:
        action, _ = sync.classify(path, old, old, reduced, "mixed", "mixed", "変更",
                                  ignore_migration=False, config_changed=True)
        assert action == "decide"


def test_interrupt_after_mkdir_removes_new_directories(tmp_path, monkeypatch):
    monkeypatch.syspath_prepend(str(SCRIPT.parent))
    sync = importlib.import_module("sync_derived_project")
    git(tmp_path, "init", "-q")
    mkdir = Path.mkdir

    def interrupted(path, *args, **kwargs):
        mkdir(path, *args, **kwargs)
        if path == tmp_path / "new":
            raise KeyboardInterrupt

    monkeypatch.setattr(Path, "mkdir", interrupted)
    with pytest.raises(ValueError, match="rolled back"):
        sync.apply(tmp_path, {"new/child": None}, {"new/child": sync.Entry(0o644, b"new")})
    assert not (tmp_path / "new").exists()


def test_unmerged_steering_index_stops_apply(tmp_path):
    repo = Repos(tmp_path)
    name = ".steering/20261224-sync/requirements.md"
    approved, _ = repo.plan()
    put(repo.project, name, "stashed")
    git(repo.project, "add", name)
    git(repo.project, "stash", "push", "-qm", "fixture")
    put(repo.project, name, "on branch")
    commit(repo.project)
    stash = subprocess.run(["git", "-C", str(repo.project), "stash", "apply"],
                           capture_output=True)
    assert stash.returncode != 0
    assert git(repo.project, "status", "--porcelain").startswith("AA ")
    assert "unmerged Git index" in repo.apply(approved).stderr
    assert (repo.project / SOURCE).read_bytes() == repo.old_meta


def test_hidden_executable_mode_change_stops_before_writing(tmp_path):
    repo = Repos(tmp_path, old="same", new="same", derived="same")
    os.chmod(repo.distribution / HARNESS, 0o755)
    repo.new = commit(repo.distribution)
    git(repo.project, "config", "core.fileMode", "false")
    approved, _ = repo.plan()
    result = repo.apply(approved)
    assert "core.fileMode=false" in result.stderr
    assert (repo.project / SOURCE).read_bytes() == repo.old_meta


def test_apply_can_unignore_a_new_path_in_the_same_transaction(tmp_path, monkeypatch):
    monkeypatch.syspath_prepend(str(SCRIPT.parent))
    sync = importlib.import_module("sync_derived_project")
    git(tmp_path, "init", "-q")
    former_gitignore = sync.Entry(0o644, b"future/\n")
    before = {".gitignore": former_gitignore, "future/new": None}
    new_file = sync.Entry(0o644, b"new")
    new_gitignore = sync.Entry(0o644, b"# future files are tracked\n")
    put(tmp_path, ".gitignore", former_gitignore.content)
    put(tmp_path, "merge.txt", new_gitignore.content)
    incoming = sync.Distribution(
        "", "", "", "", "", {"future/new": "harness"}, {"future/new": new_file},
    )
    data = {
        "files": {
            ".gitignore": {"action": "decide", "deviation": None},
            "future/new": {"action": "add", "deviation": None},
        },
        "ignored_destinations": ["future/new"],
        "workflow_renamed": False,
    }
    choices = {"plan_sha256": sync.plan_id(data), "choices": {
        ".gitignore": {
            "take": "merged", "file": "merge.txt", "sha256": digest(new_gitignore.content),
        },
    }}
    before[RECORD] = None
    updates = sync.resolve(data, before, incoming, choices, tmp_path)
    sync.apply(tmp_path, before, updates)
    assert "?? future/" in git(tmp_path, "status", "--porcelain")
