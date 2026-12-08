"""Dated steering directories must be tracked by plain `git add` in the canonical repository.

`AGENTS.md` requires `.steering/` work directories to be kept in git history. An ignore
rule for `.steering/*` forced every session to use `git add -f`, and steerings that were
not force-added never reached `main`. Keeping past steerings out of the template is the
job of the distribution manifest's allowlist, not of `.gitignore`.

The contract is verified through `git check-ignore`, which is what `git add` consults.
"""

from __future__ import annotations

import subprocess
from pathlib import Path

ROOT = Path(__file__).parents[2]

TRACKED_STEERING_PATHS = (
    ".steering/20991231-new-work/tasklist.md",
    ".steering/20991231-new-work/requirements.md",
    ".steering/20991231-new-work/acceptance-record.md",
    ".steering/example/tasklist.md",
)
# 入れ子の作業ツリー内のステアリングは、引き続き親リポジトリから無視される
NESTED_WORKTREE_STEERING = ".claude/worktrees/feature+example/.steering/20991231-new-work/tasklist.md"


def is_ignored(relative_path: str) -> bool:
    """git のignore解決で無視対象かを返す(ファイルの実在は問わない)。

    `--no-index` で index を参照させない。追跡済みのパスは index があると常に
    「無視されない」と判定され、ignore の規則そのものを確かめられないため。
    """
    result = subprocess.run(
        ["git", "check-ignore", "--no-index", "-q", "--", relative_path],
        cwd=ROOT,
        capture_output=True,
        check=False,
    )
    if result.returncode not in (0, 1):
        raise AssertionError(
            f"git check-ignore failed for {relative_path}: {result.stderr.decode(errors='replace')}"
        )
    return result.returncode == 0


def test_dated_steering_files_are_not_ignored() -> None:
    for path in TRACKED_STEERING_PATHS:
        assert not is_ignored(path), f"{path} が無視対象になっている(git add -f が必要になる)"


def test_steering_inside_nested_worktree_stays_ignored() -> None:
    assert is_ignored(NESTED_WORKTREE_STEERING)
