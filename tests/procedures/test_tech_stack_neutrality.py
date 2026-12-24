"""配布テンプレートの既定が、特定の技術スタックに結びつかない契約(配布しない)。

派生プロジェクトで、AWS などの既定への前提が多数のファイルに残っていた
(https://github.com/kanan4gh/project-uroboros-neo/issues/54)。
派生プロジェクトがプロダクトの道具を入れた後は成り立たないため、正典だけで検査する。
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

# AWS を指す語と、AWS_ で始まる環境変数名。lambda(Python の構文)は対象にしない
AWS_TERMS = re.compile(
    r"(?i)(?<![A-Za-z0-9_])((aws|cdk|sam|s3|dynamodb)(?![A-Za-z0-9_])|aws_)|cloudformation|amazon"
)
# テキストとして検査しないファイル
NON_TEXT = frozenset({"uv.lock"})


def load_script(name: str) -> ModuleType:
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


builder = load_script("build_template_distribution")


def distributed_text(relative: str) -> str:
    """作業ツリーのファイルに manifest の変換を適用した、配布物での内容。"""
    manifest = builder.load_manifest(MANIFEST)
    content = (ROOT / relative).read_bytes()
    for transformation in manifest.transformations:
        if transformation.path == relative:
            content = builder._apply_transformation(content, transformation)  # pyright: ignore[reportPrivateUsage]
    return content.decode("utf-8")


def distributed_paths() -> list[str]:
    data = json.loads(MANIFEST.read_text(encoding="utf-8"))
    return [path for path in data["include_paths"] if path not in NON_TEXT]


@pytest.mark.parametrize("relative", distributed_paths())
def test_aws_does_not_appear_in_distributed_files(relative: str) -> None:
    hits = [
        line
        for line in distributed_text(relative).splitlines()
        if AWS_TERMS.search(line)
    ]
    assert hits == [], f"{relative}: {hits[:3]}"


def test_ruff_rule_selection_is_explicit() -> None:
    data = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    select = data["tool"]["ruff"]["lint"]["select"]
    assert {"E", "F", "I"} <= set(select)


def test_agents_md_lists_every_quality_gate_command() -> None:
    """add-feature の段1は、AGENTS.md の必須コマンドを実行する。"""
    text = AGENTS.read_text(encoding="utf-8")
    listed = text.split("\n## ハーネスの必須コマンド\n", 1)[1].split("\n## ", 1)[0]
    assert "uv run python3 scripts/local_quality_gate.py" in listed
    for command in load_script("local_quality_gate").COMMANDS:
        script = next((arg for arg in command.argv if arg.startswith("scripts/")), None)
        assert (script or " ".join(command.argv)) in listed, command.name
