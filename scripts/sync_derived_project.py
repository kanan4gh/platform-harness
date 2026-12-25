#!/usr/bin/env python3
"""Plan and apply a local platform-harness distribution update."""

from __future__ import annotations

import argparse
import difflib
import hashlib
import json
import os
import re
import stat
import subprocess
import sys
import tempfile
import tomllib
import unicodedata
from collections import Counter
from dataclasses import asdict, dataclass
from pathlib import Path, PurePosixPath
from typing import Any, Iterable, Sequence
from uuid import uuid4

# Planning must not create an import cache beside the canonical scripts.
sys.dont_write_bytecode = True
from build_template_distribution import TAG_PATTERN, parse_manifest  # noqa: E402
from harness_checksum_lint import (  # noqa: E402
    DEVIATIONS_PATH,
    METADATA_PATH,
    deviation_matches,
    parse_deviation_rows,
)

MANIFEST = "distribution/template-manifest.json"
SYNC_SCRIPTS = (
    "sync_derived_project.py",
    "build_template_distribution.py",
    "harness_checksum_lint.py",
)
FORMAT = 1
FILE_MODES = {"100644": 0o644, "100755": 0o755}
STEERING = re.compile(r"\.steering/\d{8}-[^/]+/.+")
PRESERVED_NOTICE = "派生の版を残した。配布側に変更あり"
WORKFLOW_TEST = "tests/automation/test_workflow_structure.py"
OLD_WORKFLOW = ".github/workflows/steering-lint.yml"
NEW_WORKFLOW = ".github/workflows/local-quality-gate.yml"

# 根拠 A: derived-customization「派生の内容を守るファイル」
# 根拠 B: derived-customization「想定済みの差分」
# 根拠 C: v1.15.0 のタグの derived-project-rollout と derived-customization（過去の版の移行）
#
# 対象                     | 理由と規則                                | 根拠
# .gitignore               | 初期値を保持し、Git 除外の分離時だけ裁定する | A、C
# README.md                | 初期値を保持し、派生での欠落も保持する       | A
# docs/derived-deviations.md | 派生の記録は配布終了後も保持する           | A、記入のタイミング
# .python-version          | 統合後の Python 要件に合う版を確認する       | B
# uv.lock                  | pyproject.toml の統合後に再生成する          | B
# 旧ワークフロー名         | 新旧パスと関連テストを同時に扱う              | C
INITIAL_VALUES = {".gitignore", "README.md"}
PYTHON_FILES = {".python-version", "uv.lock"}


@dataclass(frozen=True)
class Entry:
    mode: int
    content: bytes


@dataclass(frozen=True)
class Distribution:
    commit: str
    tree: str
    tag: str
    source_commit: str
    manifest_sha256: str
    zones: dict[str, str]
    files: dict[str, Entry]


@dataclass
class Row:
    action: str
    reason: str
    previous_zone: str | None
    zone: str | None
    deviation: str | None
    previous: tuple[int, str] | None
    distribution: tuple[int, str] | None
    derived: tuple[int, str] | None
    notice: str = ""
    distribution_diff: str = ""
    derived_diff: str = ""
    merge_preview: str = ""


def require(condition: object, reason: str) -> None:
    if not condition:
        raise ValueError(reason)


def sha(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def encode(value: object) -> bytes:
    return (json.dumps(value, sort_keys=True, indent=2, ensure_ascii=False) + "\n").encode()


def git(root: Path, *args: str, input_data: bytes | None = None) -> bytes:
    env = {key: val for key, val in os.environ.items() if not key.startswith("GIT_")}
    env.update(
        GIT_NO_REPLACE_OBJECTS="1",
        GIT_NO_LAZY_FETCH="1",
        GIT_OPTIONAL_LOCKS="0",
        GIT_ALLOW_PROTOCOL="",
    )
    return subprocess.run(
        ["git", "-C", str(root), "-c", "core.fsmonitor=false", *args],
        input=input_data, capture_output=True, check=True, env=env,
    ).stdout


def oid(root: Path, revision: str, kind: str = "commit") -> str:
    return git(root, "rev-parse", "--verify", "--end-of-options",
               f"{revision}^{{{kind}}}").decode().strip()


def alias(name: str) -> str:
    return unicodedata.normalize("NFD", name).casefold()


def valid_path(name: str) -> str:
    path = PurePosixPath(name)
    require(
        path.parts and not path.is_absolute() and path.as_posix() == name
        and not any(c in name for c in "\\:")
        and not any(ord(c) < 32 or ord(c) == 127 for c in name)
        and not any(alias(part) in {"..", ".git"} for part in path.parts),
        f"unsafe path: {name!r}",
    )
    return name


def safe_path(root: Path, name: str) -> Path:
    path = root
    for part in PurePosixPath(valid_path(name)).parts:
        if path.exists():
            require(path.is_dir(), f"non-directory parent: {path}")
            marker = path / ".git"
            require(path == root or not (marker.exists() or marker.is_symlink()),
                    f"nested Git worktree: {path}")
            for child in path.iterdir():
                require(child.name == part or alias(child.name) != alias(part),
                        f"path alias: {child} and {part}")
        path /= part
        require(not path.is_symlink(), f"symlink: {path}")
    return path


def actual(root: Path, name: str) -> Entry | None:
    path = safe_path(root, name)
    if not path.exists():
        return None
    mode = path.stat().st_mode
    require(stat.S_ISREG(mode), f"non-regular file: {path}")
    return Entry(stat.S_IMODE(mode), path.read_bytes())


def tree_entries(root: Path, commit: str) -> dict[str, tuple[str, str]]:
    entries = {}
    for raw in git(root, "ls-tree", "-rz", commit).split(b"\0")[:-1]:
        header, name = raw.split(b"\t", 1)
        mode, _, object_id = header.decode().split()
        entries[os.fsdecode(name)] = (mode, object_id)
    return entries


def read_blobs(repo: Path, object_ids: Iterable[str]) -> dict[str, bytes]:
    objects = tuple(dict.fromkeys(object_ids))
    batch = git(repo, "cat-file", "--batch", input_data=b"".join(
        object_id.encode() + b"\n" for object_id in objects
    ))
    blobs = {}
    cursor = 0
    for object_id in objects:
        end = batch.index(b"\n", cursor)
        reported, kind, size = batch[cursor:end].decode().split()
        require(reported == object_id and kind == "blob", f"not a distribution blob: {object_id}")
        cursor = end + 1 + int(size)
        blobs[object_id] = batch[end + 1:cursor]
        cursor += 1
    return blobs


def read_distribution(repo: Path, canonical: Path, revision: str) -> Distribution:
    commit = oid(repo, revision)
    entries = tree_entries(repo, commit)
    validate_paths(entries)
    blobs = read_blobs(repo, [object_id for _, object_id in entries.values()])
    files = {}
    for name, (mode, object_id) in entries.items():
        require(mode in FILE_MODES, f"unsupported distribution file: {name} ({mode})")
        files[name] = Entry(FILE_MODES[mode], blobs[object_id])

    meta = json.loads(files[METADATA_PATH].content)
    tag = meta["source_tag"]
    require(isinstance(tag, str) and TAG_PATTERN.fullmatch(tag), "invalid source tag")
    source = oid(canonical, f"refs/tags/{tag}")
    require(meta["source_commit"] == source, f"{tag}: source commit mismatch")
    raw_manifest = git(canonical, "show", f"{source}:{MANIFEST}")
    manifest = parse_manifest(raw_manifest, label=f"{tag}:{MANIFEST}")
    require(meta["manifest_version"] == manifest.schema_version
            and meta["source_repository"] == manifest.source_repository,
            f"{tag}: distribution provenance disagrees with manifest")
    zones = dict(manifest.path_zones)
    require(zones.keys() == files.keys() - {METADATA_PATH},
            f"{tag}: distribution paths disagree with manifest")
    checksums = meta["harness_checksums"]
    expected = {p: sha(files[p].content) for p in zones if zones[p] == "harness"}
    require(expected and checksums["algorithm"] == "sha256" and checksums["files"] == expected,
            f"{tag}: harness checksums disagree with distribution")
    return Distribution(commit, oid(repo, commit, "tree"), tag, source,
                        sha(raw_manifest), zones, files)


def validate_paths(paths: Iterable[str]) -> None:
    aliases: dict[str, str] = {}
    for name in paths:
        for part in (*PurePosixPath(valid_path(name)).parents, PurePosixPath(name)):
            if part == PurePosixPath("."):
                continue
            spelling = part.as_posix()
            prior = aliases.setdefault(alias(spelling), spelling)
            require(prior == spelling, f"path aliases: {spelling} and {prior}")


def records(entry: Entry | None) -> tuple[tuple[str, str], ...]:
    records_by_path: list[tuple[str, str]] = []
    for target, cells in parse_deviation_rows(entry.content.decode() if entry else ""):
        require(len(cells) >= 4, f"incomplete deviation: {target}")
        kind, classification = cells[0], cells[3]
        require(kind in {"変更", "削除"} and classification in {"Preserve", "Merge manually"}
                and (kind != "削除" or classification == "Preserve"),
                f"invalid deviation: {target}")
        records_by_path.append((target, kind))
    return tuple(records_by_path)


def recorded(name: str, rows: tuple[tuple[str, str], ...]) -> str | None:
    kinds = {kind for target, kind in rows if deviation_matches(name, target)}
    require(len(kinds) <= 1, f"contradictory deviation: {name}")
    return next(iter(kinds), None)


def update_action(base: Entry | None, incoming: Entry | None, ours: Entry | None) -> str:
    if ours == incoming:
        return "keep"
    if incoming is None:
        return "delete"
    return "add" if base is None or ours is None else "replace"


def product_fields_only(base: Entry | None, ours: Entry | None) -> bool:
    if base is None or ours is None or base.mode != ours.mode:
        return False
    comparable = []
    include_paths = []
    try:
        for item in (base, ours):
            config = tomllib.loads(item.content.decode())
            project = config.get("project", {})
            project.pop("name", None)
            project.pop("description", None)
            pyright = config.get("tool", {}).get("basedpyright", {})
            include_paths.append(set(pyright.pop("include", [])))
            comparable.append(config)
    except (UnicodeError, ValueError, AttributeError, TypeError):
        return False
    return comparable[0] == comparable[1] and include_paths[0] <= include_paths[1]


def classify(
    name: str, base: Entry | None, incoming: Entry | None, ours: Entry | None,
    before_zone: str | None, zone: str | None, deviation: str | None, *,
    ignore_migration: bool, config_changed: bool,
) -> tuple[str, str]:
    zone_changed = before_zone != zone and base is not None and incoming is not None
    changed = base != incoming or zone_changed
    if name == METADATA_PATH:
        return ("keep" if base == incoming else "source"), "配布物の出所"
    if name == DEVIATIONS_PATH:
        return "keep", "派生固有差分の記録"
    if name == ".gitignore" and ignore_migration:
        return "decide", "Git 除外の分離。規則の効力を確認"
    if name in INITIAL_VALUES:
        return "keep", "手順の派生優先規則"
    if deviation == "削除":
        if ours is not None or changed:
            return "decide", "除外の記録あり。復活させず裁定"
        return "keep", "除外の記録あり"
    if base is None and ours is not None and incoming is not None:
        return "decide", "配布追加と派生の既存パスが衝突"
    if name in PYTHON_FILES and (changed or config_changed):
        reason = ("統合後の requires-python と実行要件を確認" if name == ".python-version"
                  else "pyproject.toml の統合後に uv lock で再生成")
        return "decide", reason
    if deviation == "変更":
        if changed or ours is None:
            return "decide", "記録済みの派生差分と配布変更・欠落"
        return "keep", "記録済みの派生差分"
    if before_zone and zone and before_zone != zone:
        return "decide", "ゾーンの移行"
    if "project" in (zone, before_zone):
        if ours is None and incoming is not None:
            return "add", "対象にないプロジェクトゾーンのファイル"
        return "keep", "プロジェクトゾーンの版を保持"
    if ours == base:
        return update_action(base, incoming, ours), "派生未変更"
    if not changed and (
        name == "uv.lock" and ours is not None
        or name == "pyproject.toml" and product_fields_only(base, ours)
    ):
        return "keep", "想定済みの派生差分"
    return "decide", "未記録の派生差分"


def check_worktree(root: Path, managed: set[str]) -> str:
    reported = Path(os.fsdecode(git(root, "rev-parse", "--show-toplevel").rstrip(b"\n")))
    require(reported.resolve() == root, "project is not its Git root")
    for marker in ("MERGE_HEAD", "CHERRY_PICK_HEAD", "REVERT_HEAD", "rebase-merge",
                   "rebase-apply", "sequencer"):
        path = git(root, "rev-parse", "--path-format=absolute", "--git-path", marker)
        marker_path = Path(os.fsdecode(path.rstrip(b"\n")))
        require(not marker_path.exists(), f"Git operation active: {marker}")

    # Git status can invoke a configured clean/process filter. Inspect raw bytes ourselves instead.
    keys = git(root, "config", "--null", "--list", "--name-only").split(b"\0")
    overrides = []
    for key in keys:
        if key.startswith(b"filter.") and key.endswith((b".process", b".clean", b".required")):
            value = "false" if key.endswith(b".required") else ""
            overrides.extend(("-c", f"{os.fsdecode(key)}={value}"))
    index_modes = {}
    for item in git(root, "ls-files", "-v", "--stage", "-z").split(b"\0")[:-1]:
        header, raw_name = item.split(b"\t", 1)
        flag, mode, _, stage = header.decode().split()
        name = os.fsdecode(raw_name)
        require(name not in managed or flag == "H" and stage == "0",
                f"unsupported Git index flags for sync path: {name}")
        if stage == "0":
            index_modes[name] = mode
    status = git(root, *overrides, "status", "--porcelain=v1", "-z", "--no-renames",
                 "--untracked-files=all", "--ignore-submodules=none")
    for item in status.split(b"\0")[:-1]:
        name = os.fsdecode(item[3:])
        require(item[:2] not in {b"DD", b"AU", b"UD", b"UA", b"DU", b"AA", b"UU"},
                f"unmerged Git index: {name}")
        require(name not in managed and STEERING.fullmatch(name), f"dirty worktree: {name}")
        require(name not in index_modes or index_modes[name] in FILE_MODES,
                f"non-regular steering entry in Git index: {name}")
        path = safe_path(root, name)
        require(not path.exists() or path.is_file(), f"non-regular steering file: {name}")
    return oid(root, "HEAD")


def git_entry(entry: Entry | None) -> Entry | None:
    if entry is None:
        return None
    mode = FILE_MODES["100755" if entry.mode & stat.S_IXUSR else "100644"]
    return Entry(mode, entry.content)


def ignored_destinations(root: Path, paths: Iterable[str]) -> list[str]:
    names = sorted(paths)
    if not names:
        return []
    payload = b"".join(os.fsencode(name) + b"\0" for name in names)
    try:
        ignored = git(root, "check-ignore", "--no-index", "-z", "--stdin", input_data=payload)
    except subprocess.CalledProcessError as exc:
        if exc.returncode == 1:
            return []
        raise
    return [os.fsdecode(name) for name in ignored.split(b"\0")[:-1]]


def fingerprint(entry: Entry | None) -> tuple[int, str] | None:
    return (entry.mode, sha(entry.content)) if entry else None


def text(entry: Entry | None) -> str:
    return entry.content.decode(errors="backslashreplace") if entry else ""


def diff(name: str, base: Entry | None, other: Entry | None, side: str) -> str:
    if base == other:
        return ""
    header = f"mode: {base.mode:#o}" if base else "前回: なし"
    tail = f"mode: {other.mode:#o}" if other else f"{side}: なし"
    details = f"{header} → {tail}\n" if header != tail else ""
    if any(entry and b"\0" in entry.content for entry in (base, other)):
        return details + "バイナリの差分。計画の SHA-256 を参照。\n"
    lines = difflib.unified_diff(
        text(base).splitlines(keepends=True), text(other).splitlines(keepends=True),
        f"previous/{name}", f"{side}/{name}", n=2,
    )
    rendered = []
    for line in lines:
        if line.endswith("\r\n"):
            rendered.append(line[:-2] + " [CRLF]\n")
        elif line.endswith("\n"):
            rendered.append(line)
        else:
            rendered.append(line + "\n\\ No newline at end of file\n")
    return details + "".join(rendered)


def merge_preview(base: Entry | None, incoming: Entry | None, ours: Entry | None) -> str:
    if not (base and incoming and ours) or any(
        b"\0" in entry.content for entry in (base, incoming, ours)
    ):
        return ""
    with tempfile.TemporaryDirectory() as temp:
        inputs = [Path(temp, label) for label in ("derived", "previous", "distribution")]
        for path, entry in zip(inputs, (ours, base, incoming), strict=True):
            path.write_bytes(entry.content)
        process = subprocess.run(
            ["git", "merge-file", "-p", "--diff3", "-L", "derived", "-L", "previous",
             "-L", "distribution", *inputs], capture_output=True,
        )
    if process.returncode < 0 or process.stderr:
        raise ValueError(process.stderr.decode(errors="replace") or "git merge-file failed")
    return process.stdout.decode(errors="backslashreplace")


def release_details(distribution: Distribution) -> dict[str, str]:
    return {key: getattr(distribution, key) for key in
            ("commit", "tree", "tag", "source_commit", "manifest_sha256")}


def plan(root: Path, repo: Path, canonical: Path, old: str, new: str) -> tuple[
    dict[str, object], dict[str, Entry | None], Distribution,
]:
    previous = read_distribution(repo, canonical, old)
    incoming = read_distribution(repo, canonical, new)
    names = previous.files.keys() | incoming.files.keys() | {DEVIATIONS_PATH}
    validate_paths(names)
    head = check_worktree(root, names)
    tracked = tree_entries(root, head)
    for name in names:
        for parent in PurePosixPath(name).parents:
            tracked_parent = tracked.get(parent.as_posix())
            require(not tracked_parent or tracked_parent[0] != "160000",
                    f"sync path belongs to a Git submodule: {name}")
    snapshots = {name: actual(root, name) for name in sorted(names)}
    tracked_ids = {name: tracked[name] for name in names & tracked.keys()}
    for name, (mode, _) in tracked_ids.items():
        require(mode in FILE_MODES, f"unsupported tracked file: {name}")
    blobs = read_blobs(root, [object_id for _, object_id in tracked_ids.values()])
    for name, entry in snapshots.items():
        if name in tracked_ids:
            mode, object_id = tracked_ids[name]
            require(entry is not None and entry.content == blobs[object_id]
                    and bool(entry.mode & stat.S_IXUSR) == (mode == "100755"),
                    f"worktree differs from HEAD: {name}")
        else:
            require(entry is None, f"untracked or ignored file overlaps sync: {name}")

    require(git_entry(snapshots[METADATA_PATH]) == previous.files[METADATA_PATH],
            "source record differs from previous distribution")
    deviations = records(snapshots[DEVIATIONS_PATH])
    ignore_migration = (".claude/.gitignore" not in previous.files
                        and ".claude/.gitignore" in incoming.files)
    old_config = previous.files.get("pyproject.toml")
    new_config = incoming.files.get("pyproject.toml")
    config_changed = old_config != new_config
    ignored = ignored_destinations(root, (p for p, entry in snapshots.items() if entry is None))
    rows = {}
    for name, snapshot in snapshots.items():
        ours = git_entry(snapshot)
        base, updated = previous.files.get(name), incoming.files.get(name)
        before_zone, zone = previous.zones.get(name), incoming.zones.get(name)
        intent = recorded(name, deviations)
        action, reason = classify(name, base, updated, ours, before_zone, zone, intent,
                                  ignore_migration=ignore_migration, config_changed=config_changed)
        notice = ""
        if action == "keep" and base != updated and (
            name in INITIAL_VALUES or "project" in (before_zone, zone) and name != DEVIATIONS_PATH
        ):
            notice = PRESERVED_NOTICE
        if name in ignored and action in {"add", "decide"}:
            notice = "Git の除外設定に一致。追加する場合は適用後の除外設定を確認"
        rows[name] = Row(action, reason, before_zone, zone, intent, fingerprint(base),
                         fingerprint(updated), fingerprint(ours), notice)

    workflow_paths = (OLD_WORKFLOW, NEW_WORKFLOW, WORKFLOW_TEST)
    workflow_renamed = (OLD_WORKFLOW in previous.files and OLD_WORKFLOW not in incoming.files
                        and NEW_WORKFLOW in incoming.files and NEW_WORKFLOW not in previous.files)
    if workflow_renamed and any(rows[path].action == "decide" or rows[path].deviation
                                for path in workflow_paths if path in rows):
        for path in workflow_paths:
            if path in rows:
                rows[path].action = "decide"
                rows[path].reason = "旧ワークフロー、改名先、関連テストをまとめて裁定"

    if rows.get("pyproject.toml") and rows["pyproject.toml"].action == "decide":
        for name in PYTHON_FILES & rows.keys():
            rows[name].action = "decide"
            rows[name].reason = "pyproject.toml の統合に合わせて確認"

    for name, row in rows.items():
        base, updated = previous.files.get(name), incoming.files.get(name)
        ours = git_entry(snapshots[name])
        if row.notice or row.action == "decide":
            row.distribution_diff = diff(name, base, updated, "distribution")
        if row.action == "decide":
            row.derived_diff = diff(name, base, ours, "derived")
            if row.zone in {"mixed", "project"} and name != "uv.lock":
                row.merge_preview = merge_preview(base, updated, ours)

    tool_directory = Path(__file__).resolve().parent
    tools = {name: sha((tool_directory / name).read_bytes()) for name in SYNC_SCRIPTS}
    return {
        "format": FORMAT, "previous": release_details(previous),
        "incoming": release_details(incoming),
        "tools": tools, "workflow_renamed": workflow_renamed, "ignored_destinations": ignored,
        "tracks_executable_bit": git(
            root, "config", "--type=bool", "--default=true", "--get", "core.filemode",
        ).strip() == b"true",
        "files": {name: asdict(row) for name, row in rows.items()},
    }, snapshots, incoming


def pending_paths(plan_data: dict[str, Any]) -> set[str]:
    return {name for name, row in plan_data["files"].items() if row["action"] == "decide"}


def plan_id(data: dict[str, Any]) -> str:
    return sha(encode(data))


def template(data: dict[str, Any]) -> dict[str, object]:
    return {"plan_sha256": plan_id(data),
            "choices": {name: {"take": ""} for name in sorted(pending_paths(data))}}


def decision_choices(data: dict[str, Any], decisions: dict[str, Any]) -> dict[str, Any]:
    require(decisions["plan_sha256"] == plan_id(data), "decisions are for another plan")
    choices: dict[str, Any] = decisions["choices"]
    pending = pending_paths(data)
    require(choices.keys() == pending,
            f"missing decisions: {sorted(pending - choices.keys())}; "
            f"unexpected decisions: {sorted(choices.keys() - pending)}")
    return choices


def decision_input(directory: Path, choice: dict[str, Any]) -> Entry:
    entry = actual(directory, choice["file"])
    if entry is None:
        raise ValueError(f"missing decision input: {choice['file']}")
    mode = int(choice.get("mode", "755" if entry.mode & stat.S_IXUSR else "644"), 8)
    require(mode in FILE_MODES.values(), f"invalid decision mode: {mode:o}")
    return Entry(mode, entry.content)


def seal(
    data: dict[str, Any], directory: Path, draft: dict[str, Any],
) -> dict[str, Any]:
    choices = decision_choices(data, draft)
    for choice in choices.values():
        require(choice["take"] in {"derived", "distribution", "merged"}, "invalid decision")
        if choice["take"] == "merged":
            entry = decision_input(directory, choice)
            choice.update(sha256=sha(entry.content), mode=f"{entry.mode:o}")
    if "deviations" in draft:
        choice = draft["deviations"]
        entry = decision_input(directory, choice)
        choice.update(sha256=sha(entry.content), mode=f"{entry.mode:o}")
    return draft


def read_sealed(directory: Path, choice: dict[str, Any]) -> Entry:
    entry = decision_input(directory, choice)
    require(choice.get("sha256") == sha(entry.content), f"decision input changed: {choice['file']}")
    return entry


def resolve(
    data: dict[str, Any], before: dict[str, Entry | None], new: Distribution,
    decisions: dict[str, Any], directory: Path,
) -> dict[str, Entry | None]:
    choices = decision_choices(data, decisions)
    updates = {p: new.files.get(p) for p, row in data["files"].items()
               if row["action"] in {"add", "replace", "delete", "source"}}
    for path, choice in choices.items():
        take = choice["take"]
        require(take in {"derived", "distribution", "merged"}, f"invalid decision: {path}")
        if take == "distribution":
            updates[path] = new.files.get(path)
        if take == "merged":
            updates[path] = read_sealed(directory, choice)
    if "deviations" in decisions:
        updates[DEVIATIONS_PATH] = read_sealed(directory, decisions["deviations"])

    final = before | updates
    deviations = records(final[DEVIATIONS_PATH])
    exact_records = {target for target, _ in deviations}
    for name, row in data["files"].items():
        intent = recorded(name, deviations)
        entry = git_entry(final[name])
        require(intent != "削除" or entry is None, f"recorded deletion would exist: {name}")
        require(intent != "変更" or entry is not None, f"recorded change would be absent: {name}")
        if row["deviation"] == "削除" and entry is not None:
            require(name in choices, f"excluded file would return without a decision: {name}")
        if name not in new.files and entry is None and before[name] is not None:
            require(name not in exact_records, f"remove obsolete deviation: {name}")
        if intent == "変更" and entry is not None and entry == new.files.get(name) and (
            name in choices or row["deviation"] != "変更"
        ):
            require(name not in exact_records, f"remove deviation restored to distribution: {name}")
        if new.zones.get(name) == "harness":
            require(entry == new.files[name] or intent in {"削除", "変更"},
                    f"result and deviation record disagree: {name}")
    if data["workflow_renamed"]:
        require(final.get(OLD_WORKFLOW) is None, f"old workflow would remain: {OLD_WORKFLOW}")
        if data["files"][OLD_WORKFLOW]["deviation"] == "削除":
            require(final[NEW_WORKFLOW] is None, f"excluded workflow would return: {NEW_WORKFLOW}")
            require(recorded(NEW_WORKFLOW, deviations) == "削除"
                    and OLD_WORKFLOW not in exact_records, "move exclusion record to new workflow")
    for name in data["ignored_destinations"]:
        ignore_changes = any(
            (parent / ".gitignore").as_posix() in updates for parent in PurePosixPath(name).parents
        )
        require(updates.get(name) is None or ignore_changes,
                f"new sync file would be ignored by Git: {name}")
    if not data.get("tracks_executable_bit", True):
        for name, entry in updates.items():
            original = before[name]
            old_bit = bool(original and original.mode & stat.S_IXUSR)
            require(entry is None or bool(entry.mode & stat.S_IXUSR) == old_bit,
                    f"core.fileMode=false would hide executable-bit change: {name}")
    return {p: val for p, val in updates.items() if val != before.get(p)}


def install(root: Path, name: str, entry: Entry | None, created: list[Path]) -> None:
    target = safe_path(root, name)
    if entry is None:
        target.unlink()
        return
    for parent in reversed(target.parents):
        if root in parent.parents and not parent.exists():
            created.append(parent)
            try:
                parent.mkdir()
            except FileExistsError:
                created.pop()
                raise
    temporary = target.parent / f".sync-{uuid4().hex}"
    cleanup = True
    try:
        with temporary.open("xb") as file:
            file.write(entry.content)
            os.fchmod(file.fileno(), entry.mode)
        os.replace(temporary, target)
    except FileExistsError:
        cleanup = False
        raise
    finally:
        if cleanup:
            temporary.unlink(missing_ok=True)


def write_order(paths: Iterable[str]) -> list[str]:
    return sorted(paths, key=lambda path: (path == METADATA_PATH, path))


def apply(root: Path, before: dict[str, Entry | None], updates: dict[str, Entry | None]) -> None:
    for name, old in before.items():
        require(actual(root, name) == old, f"sync input changed: {name}")
    paths = write_order(updates)
    applied: list[str] = []
    created: list[Path] = []
    new_files = [name for name in paths if before[name] is None and updates[name] is not None]
    try:
        for name in paths:
            if name == METADATA_PATH:
                ignored = ignored_destinations(root, new_files)
                require(not ignored, f"new sync files would be ignored by Git: {ignored}")
            require(actual(root, name) == before[name], f"write target changed: {name}")
            applied.append(name)
            install(root, name, updates[name], created)
        if METADATA_PATH not in updates:
            ignored = ignored_destinations(root, new_files)
            require(not ignored, f"new sync files would be ignored by Git: {ignored}")
    except (Exception, KeyboardInterrupt) as failure:
        errors = []
        for name in reversed(applied):
            try:
                current = actual(root, name)
                if current != before[name]:
                    require(current == updates[name], f"external edit: {name}")
                    install(root, name, before[name], created)
            except (OSError, ValueError) as error:
                errors.append(str(error))
        for directory in reversed(created):
            try:
                if directory.exists():
                    directory.rmdir()
            except OSError as error:
                errors.append(str(error))
        if errors:
            detail = f"rollback incomplete: {errors}; original failure: {failure}"
            raise ValueError(detail) from failure
        raise ValueError(f"rolled back {len(applied)} paths: {failure}") from failure


SUMMARY_GROUPS = (
    ("置換（Replace from canonical）", "replace"),
    ("追加（Add from canonical）", "add"),
    ("削除（旧パス・配布終了）", "delete"),
    ("保持した独自変更（Preserve）", "preserve"),
    ("裁定（Merge manually）", "decide"),
    ("通知", "notice"),
    ("出所の更新", "source"),
)


def summary(data: dict[str, Any]) -> str:
    groups: dict[str, list[str]] = {action: [] for _, action in SUMMARY_GROUPS}
    for name, row in data["files"].items():
        action = row["action"]
        item = f"- `{name}` — {row['reason']}"
        if action != "keep":
            groups[action].append(item)
        elif row["derived"] != row["previous"] or row["deviation"] or row["notice"]:
            groups["preserve"].append(item)
        if row["notice"]:
            groups["notice"].append(f"- `{name}` — {row['notice']}")
        for key, label in (("distribution_diff", "配布側"), ("derived_diff", "派生側"),
                           ("merge_preview", "統合案")):
            if row[key]:
                group = groups["notice"] if action == "keep" else groups[action]
                details = row[key].rstrip()
                fence = "`" * max(3, max((len(m) + 1 for m in re.findall(r"`{3,}", details)),
                                        default=3))
                group.extend((f"\n  {label}\n", f"  {fence}diff",
                              *(f"  {line}" for line in details.splitlines()), f"  {fence}"))
    lines = [
        "# 同期manifest", "",
        f"- 配布: {data['previous']['tag']} / {data['previous']['commit']}"
        f" → {data['incoming']['tag']} / {data['incoming']['commit']}",
        f"- 計画 ID: `{plan_id(data)}`",
    ]
    for heading, action in SUMMARY_GROUPS:
        items = groups[action]
        count = sum(item.startswith("- ") for item in items)
        lines.extend(("", f"## {heading}（{count}件）", "", *(items or ["なし"])))
    return "\n".join(lines) + "\n"


def read_json(path: Path) -> dict[str, Any]:
    result = json.loads(path.read_bytes())
    require(isinstance(result, dict), f"expected JSON object: {path}")
    return result


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    for action in ("plan", "apply"):
        command = commands.add_parser(action)
        for arg in ("project", "distribution", "canonical"):
            command.add_argument(arg, type=Path)
        command.add_argument("old")
        command.add_argument("new")
        if action == "apply":
            command.add_argument("--plan", type=Path, required=True)
            command.add_argument("--decisions", type=Path)
    for action in ("summary", "decisions-template", "seal-decisions"):
        command = commands.add_parser(action)
        command.add_argument("--plan", type=Path, required=True)
        if action == "seal-decisions":
            command.add_argument("--draft", type=Path, required=True)

    args = parser.parse_args(argv)
    try:
        if args.action in {"summary", "decisions-template", "seal-decisions"}:
            data = read_json(args.plan)
            require(data["format"] == FORMAT, "unsupported plan format")
            if args.action == "summary":
                print(summary(data), end="")
            elif args.action == "decisions-template":
                sys.stdout.buffer.write(encode(template(data)))
            else:
                draft = read_json(args.draft)
                sys.stdout.buffer.write(encode(seal(data, args.draft.parent.resolve(), draft)))
            return 0
        require(not args.project.is_symlink(), "project root is a symlink")
        root = args.project.resolve()
        data, before, incoming = plan(root, args.distribution, args.canonical, args.old, args.new)
        if args.action == "plan":
            sys.stdout.buffer.write(encode(data))
            return 0
        approved = read_json(args.plan)
        require(approved.get("tools") == data["tools"], "sync tool or shared reader changed")
        require(encode(approved) == encode(data), "approved plan is stale")
        decisions = read_json(args.decisions) if args.decisions else {
            "plan_sha256": plan_id(data), "choices": {},
        }
        directory = args.decisions.parent.resolve() if args.decisions else root
        updates = resolve(data, before, incoming, decisions, directory)
        apply(root, before, updates)
        counts: Counter[str] = Counter()
        for name in write_order(updates):
            entry = updates[name]
            action = ("source" if name == METADATA_PATH else
                      update_action(before[name], entry, before[name]))
            counts[action] += 1
            print(f"{action}\t{name}")
        print(" ".join(f"{action}={counts[action]}"
                       for action in ("replace", "add", "delete", "source")))
        print(f"updated {len(updates)} paths")
        return 0
    except subprocess.CalledProcessError as exc:
        detail = exc.stderr.decode(errors="replace").strip()
        print(f"sync stopped: {exc}; {detail}", file=sys.stderr)
    except (ValueError, OSError, KeyError, IndexError, TypeError, AttributeError) as exc:
        print(f"sync stopped: {exc}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
