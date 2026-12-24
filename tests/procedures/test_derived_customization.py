"""派生プロジェクトの「残す・外す」の一覧と記録の書式を、実物と照合する(配布しない)。

一覧の path の不足と参照切れは検出するが、外したときに落ちる検査までは証明しない。
"""

from __future__ import annotations

import importlib.util
import json
import re
import sys
from pathlib import Path
from types import ModuleType

ROOT = Path(__file__).parents[2]
CUSTOMIZATION = ROOT / "docs" / "procedures" / "derived-customization.md"
ROLLOUT = ROOT / "docs" / "procedures" / "derived-project-rollout.md"
AGENTS = ROOT / "AGENTS.md"
MANIFEST = ROOT / "distribution" / "template-manifest.json"
POLICY = ROOT / "scripts" / "metered_automation_policy.json"

TABLE_PATH = re.compile(
    r"`((?:\.(?:agents|claude|codex|devcontainer|github|kiro|steering)/|docs/|scripts/|tests/)"
    r"[\w./-]*|[\w.-]+\.(?:md|toml|lock|example))`"
)


def load_script(name: str) -> ModuleType:
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def section(text: str, start: str, end: str) -> str:
    assert text.count(start) == 1, start
    begin = text.index(start)
    return text[begin : text.index(end, begin + len(start))]


def include_paths() -> list[str]:
    return json.loads(MANIFEST.read_text(encoding="utf-8"))["include_paths"]


def removal_tables() -> str:
    text = CUSTOMIZATION.read_text(encoding="utf-8")
    return section(text, "\n## 修正箇所の一覧\n", "\n## 差分の記録\n")


def test_every_metered_lint_path_is_covered_by_the_removal_tables() -> None:
    # policy の include_paths は、外すと lint が異常終了する。一覧から漏れると気づけない
    paths = json.loads(POLICY.read_text(encoding="utf-8"))["include_paths"]
    listed = {path.rstrip("/") for path in TABLE_PATH.findall(removal_tables())}
    missing = [
        path
        for path in paths
        if path not in listed and not any(item.startswith(f"{path}/") for item in listed)
    ]
    assert missing == []


def test_paths_in_the_removal_tables_exist() -> None:
    listed = set(TABLE_PATH.findall(removal_tables()))
    assert len(listed) > 20, "一覧から path を読み取れていない"
    assert [path for path in sorted(listed) if not (ROOT / path).exists()] == []


def test_external_policy_row_names_references_outside_the_two_procedures() -> None:
    row = next(
        line
        for line in removal_tables().splitlines()
        if line.startswith("| `docs/external-automation-policy.md` |")
    )
    name = "external-automation-policy.md"
    # 方針自身と、この一覧・展開手順書の案内は、外したときの修正箇所として数えない
    own = {
        f"docs/{name}",
        CUSTOMIZATION.relative_to(ROOT).as_posix(),
        ROLLOUT.relative_to(ROOT).as_posix(),
    }
    references = {
        path
        for path in include_paths()
        if path not in own and name in (ROOT / path).read_text(encoding="utf-8")
    }
    assert references, "参照を読み取れていない"
    assert {path for path in references if f"`{path}`" not in row} == set()


def test_record_format_example_is_readable_by_the_checksum_lint() -> None:
    lint = load_script("harness_checksum_lint")
    text = CUSTOMIZATION.read_text(encoding="utf-8")
    form = section(text, "\n### 書式\n", "\n### 記入のタイミング\n")
    rows = lint.parse_deviation_rows(f"{lint.DEVIATIONS_HEADING}\n{form}")
    assert {cells[0] for _, cells in rows} == {"削除", "変更"}
    for _, cells in rows:
        assert len(cells) == 5 and all(cells)
        assert cells[3] in {"Preserve", "Merge manually"}


def test_app_test_location_lists_every_harness_test_directory() -> None:
    text = AGENTS.read_text(encoding="utf-8")
    guide = section(text, "\n## アプリのテストの置き場\n", "\n## ")
    used = {path.split("/")[1] for path in include_paths() if path.startswith("tests/")}
    assert used and {name for name in used if f"`{name}/`" not in guide} == set()
