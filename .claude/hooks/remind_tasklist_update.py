"""PostToolUseフック: 非強制のtasklist更新リマインドを注入する。

実装ファイルの編集が続いてもtasklist.mdが更新されない場合に注入する。
PATH上のpython3で直接起動されるため、標準ライブラリだけを使い、Python 3.9以上で動くように書く。
"""

from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path
from typing import Any

REMIND_THRESHOLD = 5
INCOMPLETE_PATTERN = re.compile(r"^\s*- \[ \] ", re.MULTILINE)
# 日付接頭辞を持つ作業ディレクトリのみが対象(example/ 等のサンプルを誤検出しない)
STEERING_DIR_PATTERN = re.compile(r"^\d{8}-")
STATE_FILE = Path(".claude") / "hooks" / "state" / "edit_count.json"

REMINDER = (
    f"実装ファイルの編集が{REMIND_THRESHOLD}回続いていますが、tasklist.md が更新されていません。"
    "完了したタスクがあれば .steering/ 配下の tasklist.md を [x] に更新してください。"
)


def git_common_dir(root: Path) -> Path | None:
    """rootがgitの作業ツリーのルートなら、worktree間で共通のgitディレクトリを返す。"""
    dot_git = root / ".git"
    try:
        if dot_git.is_dir():
            return dot_git.resolve()
        # worktreeとsubmoduleの.gitは「gitdir: <path>」を書いたファイル
        prefix, _, value = dot_git.read_text(encoding="utf-8").partition(":")
        if prefix != "gitdir" or not value.strip():
            return None
        git_dir = root / value.strip()
        common = git_dir / "commondir"
        if common.is_file():
            git_dir = git_dir / common.read_text(encoding="utf-8").strip()
        return git_dir.resolve() if git_dir.is_dir() else None
    except (OSError, ValueError):
        return None


def is_submodule_of(common_dir: Path, parent_common_dir: Path) -> bool:
    """common_dirが、parent_common_dirのmodules/(worktreeごとのものを含む)にあるか。"""
    for parent in common_dir.parents:
        if parent.samefile(parent_common_dir):
            parts = common_dir.relative_to(parent).parts
            return parts[0] == "modules" or (parts[0] == "worktrees" and parts[2:3] == ("modules",))
    return False


def resolve_project_root(file_path: Path, launch_root: Path) -> Path | None:
    """編集ファイルが属する作業ツリーのルートを返す。対象外のファイルならNoneを返す。

    CLAUDE_PROJECT_DIRはworktreeに入っても起動元のままなので、リポジトリの特定にだけ使う。
    """
    launch_common = git_common_dir(launch_root)
    # 大文字・小文字だけが違うパスもあるため、パスの比較にはsamefileを使う
    for parent in (launch_root / file_path).resolve().parents:
        if os.path.lexists(parent / ".git"):
            common = git_common_dir(parent)
            if common is None or launch_common is None:
                return None  # 壊れた.gitや別リポジトリの外側は探さない
            if common.samefile(launch_common):
                return parent
            if not is_submodule_of(common, launch_common):
                return None
        elif launch_common is None and parent.exists() and parent.samefile(launch_root):
            return parent  # 起動元に.gitがない場合は、その配下だけを対象にする
    return None


def has_active_steering_work(project_root: Path) -> bool:
    """最新ステアリングディレクトリのtasklist.mdに未完了タスクがあるか。"""
    steering = project_root / ".steering"
    if not steering.is_dir():
        return False
    dirs = sorted(
        (p for p in steering.iterdir() if p.is_dir() and STEERING_DIR_PATTERN.match(p.name)),
        key=lambda p: p.name,
        reverse=True,
    )
    if not dirs:
        return False
    tasklist = dirs[0] / "tasklist.md"
    if not tasklist.is_file():
        return False
    return bool(INCOMPLETE_PATTERN.search(tasklist.read_text(encoding="utf-8")))


def load_count(state_path: Path) -> int:
    try:
        data = json.loads(state_path.read_text(encoding="utf-8"))
        count = data["count"]
        return count if isinstance(count, int) and count >= 0 else 0
    except Exception:
        return 0  # fail-open: 状態が読めなければ初期化して継続


def save_count(state_path: Path, count: int) -> None:
    state_path.parent.mkdir(parents=True, exist_ok=True)
    state_path.write_text(json.dumps({"count": count}), encoding="utf-8")


def check(event: dict[str, Any], project_root: Path) -> dict[str, Any] | None:
    """リマインドが必要なら additionalContext のJSONを、不要ならNoneを返す。"""
    file_path = event.get("tool_input", {}).get("file_path", "")
    if not file_path:
        return None

    state_path = project_root / STATE_FILE

    if ".steering/" in str(Path(file_path).as_posix()) + "/":
        save_count(state_path, 0)
        return None

    if not has_active_steering_work(project_root):
        return None

    count = load_count(state_path) + 1
    if count < REMIND_THRESHOLD:
        save_count(state_path, count)
        return None

    save_count(state_path, 0)
    return {
        "hookSpecificOutput": {
            "hookEventName": "PostToolUse",
            "additionalContext": REMINDER,
        }
    }


def main() -> None:
    try:
        event = json.load(sys.stdin)
        file_path = event.get("tool_input", {}).get("file_path", "")
        launch_root = Path(os.environ.get("CLAUDE_PROJECT_DIR") or Path.cwd())
        project_root = resolve_project_root(Path(file_path), launch_root) if file_path else None
        result = check(event, project_root) if project_root is not None else None
        if result is not None:
            print(json.dumps(result, ensure_ascii=False))
    except Exception:
        pass  # fail-open: フックの不具合でユーザーの作業を止めない
    sys.exit(0)


if __name__ == "__main__":
    main()
