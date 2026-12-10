"""配布テンプレートの既定が、特定の技術スタックに結びつかない契約。

派生プロジェクト task3 の R1 で、配布テンプレート(v1.8.0)に AWS・TypeScript・npm・lint の既定への
前提が多数のファイルに分散して残っていた(https://github.com/kanan4gh/project-uroboros-neo/issues/54)。
配布物の既定はクラウドに結びつけず、AWS の語を配布物のどこにも置かない。WP-E2 で、記入欄と
切り替えの手順書をなくし、プロダクトの技術スタックの正を各プロジェクトの
``docs/architecture.md`` にした。

このテストは正典の既定を守るためのもので、配布しない(``distribution/template-manifest.json`` の
``forbidden_paths`` に入れ、``required_paths`` に入れた手順書とあわせてビルダーが検査する)。
派生プロジェクトがプロダクトの道具を入れた後は成り立たないため。
"""

from __future__ import annotations

import importlib.util
import json
import re
import sys
import tomllib
from pathlib import Path
from types import ModuleType

import pytest

ROOT = Path(__file__).parents[2]
AGENTS = ROOT / "AGENTS.md"
MANIFEST = ROOT / "distribution" / "template-manifest.json"
SKILLS = ROOT / ".claude" / "skills"

# AWS を指す語。lambda(Python の構文)は対象にしない
AWS_TERMS = re.compile(
    r"(?i)(?<![A-Za-z0-9_])(aws|cdk|sam|s3|dynamodb)(?![A-Za-z0-9_])|cloudformation|amazon"
)
# テキストとして検査しないファイル
NON_TEXT = frozenset({"uv.lock"})

EXAMPLE_NOTE = "既定の技術スタックではない"


def load_builder() -> ModuleType:
    path = ROOT / "scripts" / "build_template_distribution.py"
    spec = importlib.util.spec_from_file_location("build_template_distribution_u5", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


builder = load_builder()


def distributed_text(relative: str) -> str:
    """作業ツリーのファイルに manifest の変換を適用した、配布物での内容。"""
    manifest = builder.load_manifest(MANIFEST)
    content = (ROOT / relative).read_bytes()
    for transformation in manifest.transformations:
        if transformation.path == relative:
            content = builder._apply_transformation(content, transformation)  # pyright: ignore[reportPrivateUsage]
    return content.decode("utf-8")


def harness_tools_layer() -> str:
    text = AGENTS.read_text(encoding="utf-8")
    start = text.index("\n# ハーネスの道具と運用\n")
    end = text.index("\n# 補足", start)
    return text[start:end]


def strip_jsonc_comments(text: str) -> str:
    """文字列の外にある // 行コメントを取り除く(devcontainer.json は JSONC)。"""
    out: list[str] = []
    in_string = False
    escaped = False
    i = 0
    while i < len(text):
        char = text[i]
        if in_string:
            out.append(char)
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                in_string = False
            i += 1
            continue
        if char == '"':
            in_string = True
            out.append(char)
            i += 1
            continue
        if text.startswith("//", i):
            newline = text.find("\n", i)
            i = len(text) if newline == -1 else newline
            continue
        out.append(char)
        i += 1
    return "".join(out)


def distributed_paths() -> list[str]:
    data = json.loads(MANIFEST.read_text(encoding="utf-8"))
    return [path for path in data["include_paths"] if path not in NON_TEXT]


# --- AGENTS.md ハーネスの道具と運用 -----------------------------------------


def test_harness_required_commands_stay_in_the_harness_tools_layer() -> None:
    # add-feature 段1と最終ゲートは、AGENTS.md の「ハーネスの必須コマンド」を参照する
    layer = harness_tools_layer()
    for command in (
        "uv run pytest",
        "uv run ruff check .",
        "uv run basedpyright",
        "uv run python3 scripts/local_quality_gate.py",
    ):
        assert command in layer


def test_agents_md_states_that_steering_is_tracked_by_git() -> None:
    text = AGENTS.read_text(encoding="utf-8")
    assert "`.steering/` の作業ディレクトリは Git で追跡し、履歴として保持する" in text


def test_agents_md_refers_to_the_setup_project_exception() -> None:
    text = AGENTS.read_text(encoding="utf-8")
    assert "初回セットアップの setup-project は例外で、Issue とステアリングを作らない" in text


# --- AWS の集約 ---------------------------------------------------------------


@pytest.mark.parametrize("relative", distributed_paths())
def test_aws_does_not_appear_in_distributed_files(relative: str) -> None:
    hits = [
        line
        for line in distributed_text(relative).splitlines()
        if AWS_TERMS.search(line)
    ]
    assert hits == [], f"{relative}: {hits[:3]}"


def test_devcontainer_has_no_aws_defaults() -> None:
    raw = (ROOT / ".devcontainer" / "devcontainer.json").read_text(encoding="utf-8")
    data = json.loads(strip_jsonc_comments(raw))
    assert not any("aws" in feature.lower() for feature in data.get("features", {}))
    assert not any(".aws" in mount.lower() for mount in data.get("mounts", []))
    assert not any(key.upper().startswith("AWS_") for key in data.get("containerEnv", {}))
    extensions = data["customizations"]["vscode"]["extensions"]
    assert not any(
        "aws" in extension.lower() or "amazon" in extension.lower() for extension in extensions
    )
    # Claude Code の feature は残す(G3 の観察対象を変えない)
    assert "ghcr.io/anthropics/devcontainer-features/claude-code:1.0" in data["features"]


def test_post_create_installs_harness_tools_only() -> None:
    text = (ROOT / ".devcontainer" / "postCreate.sh").read_text(encoding="utf-8")
    assert not AWS_TERMS.search(text)
    for tool in ("uv tool install ruff", "uv tool install basedpyright"):
        assert tool in text


# --- pyproject.toml -----------------------------------------------------------


def test_ruff_rule_selection_is_explicit() -> None:
    data = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    select = data["tool"]["ruff"]["lint"]["select"]
    assert {"E", "F", "I"} <= set(select)


# --- 設計スキル -----------------------------------------------------------------


def skill_markdown_files() -> list[Path]:
    return sorted(SKILLS.rglob("*.md"))


@pytest.mark.parametrize(
    "path", skill_markdown_files(), ids=lambda path: path.relative_to(ROOT).as_posix()
)
def test_typescript_examples_are_marked_as_examples(path: Path) -> None:
    text = path.read_text(encoding="utf-8")
    if "```typescript" not in text:
        return
    assert EXAMPLE_NOTE in text, "TypeScript のコード例を持つファイルには、例である旨の注記を置く"


def test_architecture_template_has_no_default_language() -> None:
    text = (SKILLS / "architecture-design" / "template.md").read_text(encoding="utf-8")
    stack = text[text.index("### 言語・ランタイム") : text.index("### フレームワーク")]
    for name in ("Node.js", "TypeScript", "npm"):
        assert name not in stack
    assert "[言語・ランタイム]" in stack


def test_process_guide_does_not_adopt_specific_tools_by_default() -> None:
    text = (SKILLS / "development-guidelines" / "guides" / "process.md").read_text(
        encoding="utf-8"
    )
    assert "採用ツール" not in text
    assert "以下は TypeScript の場合の例である" in text


def test_gitignore_example_keeps_steering_tracked() -> None:
    text = (SKILLS / "repository-structure" / "template.md").read_text(encoding="utf-8")
    start = text.index("### .gitignore")
    end = text.index("\n### ", start + 1)
    section = text[start:end]
    assert not re.search(r"(?m)^\s*-\s*`\.steering/`", section)
    assert "`.steering/` は除外しない" in section
