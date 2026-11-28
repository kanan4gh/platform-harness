"""派生プロジェクトの「残す・外す」の基準と、差分の記録場所の契約。

派生プロジェクト task3 の R1 で、配布物を外してよいかの基準と、正典からの意図的な差分を
宣言する場所がないことが分かった(https://github.com/kanan4gh/project-uroboros-neo/issues/57)。

正典の雛形と手順書を守るためのテストで、配布しない(``distribution/template-manifest.json`` の
``include_paths`` に入れない)。派生が差分を記録したり配布物を外したりすると成り立たないため。
一覧の path の不足と参照切れは検出するが、外したときに落ちる検査までは証明しない。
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
CUSTOMIZATION = ROOT / "docs" / "procedures" / "derived-customization.md"
DEVIATIONS = ROOT / "docs" / "derived-deviations.md"
ROLLOUT = ROOT / "docs" / "procedures" / "derived-project-rollout.md"
SWITCH = ROOT / "docs" / "procedures" / "tech-stack-switch.md"
STRUCTURE_TEMPLATE = ROOT / ".claude" / "skills" / "repository-structure" / "template.md"
MANIFEST = ROOT / "distribution" / "template-manifest.json"
POLICY = ROOT / "scripts" / "metered_automation_policy.json"
THIS_TEST = "tests/procedures/test_derived_customization.py"

DEVIATION_HEADER = "| 対象 | 種類 | 内容 | 理由 | 同期時の分類 | 記録 |"
# 記録を正典の空の雛形で置き換えると、派生の差分が失われる
DEVIATIONS_SYNC_RULE = (
    "**`docs/derived-deviations.md`自体は、対象にない初回だけ`Add`、"
    "以後は`Preserve`とする。`Replace`しない**"
)
TABLE_PATH = re.compile(
    r"`((?:\.(?:agents|claude|codex|devcontainer|github|kiro|steering)/|docs/|scripts/|tests/)"
    r"[\w./-]*|[\w.-]+\.(?:md|toml|lock|example))`"
)


def load_builder() -> ModuleType:
    path = ROOT / "scripts" / "build_template_distribution.py"
    spec = importlib.util.spec_from_file_location("build_template_distribution_u7", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


builder = load_builder()


def distributed_text(path: Path) -> str:
    """作業ツリーのファイルに manifest の変換を適用した、配布物での内容。"""
    relative = path.relative_to(ROOT).as_posix()
    content = path.read_bytes()
    for transformation in builder.load_manifest(MANIFEST).transformations:
        if transformation.path == relative:
            content = builder._apply_transformation(content, transformation)  # pyright: ignore[reportPrivateUsage]
    return content.decode("utf-8")


def both_versions(path: Path) -> tuple[str, str]:
    """正典と配布物の内容。配布時の切り詰め・置換で失われないことを確かめる。"""
    return path.read_text(encoding="utf-8"), distributed_text(path)


def section(text: str, start: str, end: str) -> str:
    assert text.count(start) == 1, start
    begin = text.index(start)
    return text[begin : text.index(end, begin + len(start))]


def include_paths() -> list[str]:
    return json.loads(MANIFEST.read_text(encoding="utf-8"))["include_paths"]


def removal_tables() -> str:
    text = CUSTOMIZATION.read_text(encoding="utf-8")
    return section(text, "\n## 修正箇所の一覧\n", "\n## 差分の記録\n")


# --- 残す・外すの基準 ---------------------------------------------------------


def test_keeping_is_the_default_and_passing_checks_is_not_a_reason() -> None:
    text = CUSTOMIZATION.read_text(encoding="utf-8")
    assert "**残すのが既定である。**" in text
    assert "**検査で落ちないことは、外してよい理由にならない。**" in text
    assert "ローカル品質ゲート、steeringの状態管理、外部有料自動化の禁止を弱める変更" in text
    assert "add-feature手順のステップ4の基準でG3の要否を判定する" in text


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


# --- 差分の記録場所 -----------------------------------------------------------


def test_deviation_record_is_an_empty_form_in_the_canonical_repository() -> None:
    text = DEVIATIONS.read_text(encoding="utf-8")
    table = [line for line in text.splitlines() if line.startswith("|")]
    assert table == [DEVIATION_HEADER, "|---|---|---|---|---|---|"]
    assert "docs/procedures/derived-customization.md" in text


def test_customization_procedure_defines_the_record_format() -> None:
    text = CUSTOMIZATION.read_text(encoding="utf-8")
    assert DEVIATION_HEADER in text
    form = section(text, "\n### 書式\n", "\n### 記入のタイミング\n")
    for column in DEVIATION_HEADER.strip("| ").split(" | "):
        assert f"\n| {column} |" in form, column
    assert "種類を`削除`、分類を`Preserve`とする" in form
    assert "\n### 想定済みの差分\n" in text
    assert "派生にない初回だけAdd、以後はPreserve（Replaceしない）" in text


@pytest.mark.parametrize("version", (0, 1), ids=("canonical", "distributed"))
def test_rollout_adds_the_record_once_then_preserves_it(version: int) -> None:
    text = both_versions(ROLLOUT)[version]
    phase2 = section(text, "\n## フェーズ2:", "\n## フェーズ3:")
    assert phase2.count(DEVIATIONS_SYNC_RULE) == 1
    # この規則と食い違う記述が、展開手順書のほかの行にないこと
    conflicting = [
        line
        for line in text.splitlines()
        if "derived-deviations.md" in line
        and "Replace" in line
        and DEVIATIONS_SYNC_RULE not in line
    ]
    assert conflicting == []


@pytest.mark.parametrize("version", (0, 1), ids=("canonical", "distributed"))
def test_rollout_uses_the_record_from_planning_to_pr(version: int) -> None:
    text = both_versions(ROLLOUT)[version]
    phase1 = section(text, "\n## フェーズ1:", "\n## フェーズ2:")
    phase2 = section(text, "\n## フェーズ2:", "\n## フェーズ3:")
    phase5 = section(text, "\n## フェーズ5:", "\n## Stop条件")
    assert "`docs/derived-deviations.md`" in phase1
    assert "**同期元release版**の`docs/procedures/derived-customization.md`" in phase1
    assert "外したpathを同じ行で例外にし、同期で復活させない" in phase2
    # 既存の派生では、ファイルだけを足すと文書一覧のテストが落ちる
    assert "行の追加（`Merge manually`）を同じ同期で行う" in phase2
    assert "`docs/derived-deviations.md`へG2の裁定を反映した" in phase5


@pytest.mark.parametrize("version", (0, 1), ids=("canonical", "distributed"))
def test_rollout_separates_derived_changes_from_upstream_updates(version: int) -> None:
    text = both_versions(ROLLOUT)[version]
    phase0 = section(text, "\n## フェーズ0:", "\n## フェーズ1:")
    phase1 = section(text, "\n## フェーズ1:", "\n## フェーズ2:")
    phase2 = section(text, "\n## フェーズ2:", "\n## フェーズ3:")
    # 前回の同期元がないと、正典側の更新を派生の意図的な差分と取り違える
    assert "- 前回の同期元: platform-harness" in phase0
    assert "**前回の同期元と対象の差分**: 派生側の変更" in phase1
    assert "**前回の同期元と今回の同期元の差分**: 正典側の更新" in phase1
    # 派生が足した path まで G2 に回さない
    assert "（`src/`、`tests/app/`等）は`Preserve`とする" in phase2
    assert "`docs/derived-deviations.md`の行を優先する" in phase2
    # 正典専用のこのテストは、記録を書いた派生で落ちる
    assert f"`{THIS_TEST}`等）は、派生へ取り込まず`Exclude`とする" in phase2
    assert "**正典で改名されたpath**" in phase2


def test_new_documents_are_distributed_and_this_test_is_not() -> None:
    include = include_paths()
    assert "docs/derived-deviations.md" in include
    assert "docs/procedures/derived-customization.md" in include
    assert THIS_TEST not in include


# --- ワークフローの改名 -------------------------------------------------------


@pytest.mark.parametrize("version", (0, 1), ids=("canonical", "distributed"))
def test_rollout_explains_the_workflow_rename(version: int) -> None:
    text = both_versions(ROLLOUT)[version]
    phase3 = section(text, "\n## フェーズ3:", "\n## フェーズ4:")
    assert "`steering-lint.yml` → `local-quality-gate.yml`" in phase3
    assert "旧名と新名を並存させない" in phase3
    # 旧名の状態と利用者の意図は、改名する前に記録しておく
    assert "- 任意ワークフロー: path / 有効・無効" in section(
        text, "\n## フェーズ0:", "\n## フェーズ1:"
    )
    phase5 = section(text, "\n## フェーズ5:", "\n## Stop条件")
    assert "preflightの記録と照合する" in phase5
    # 改名後の状態は、default branch に載った後でしか確認できない
    assert phase5.index("G4で人がPRをマージする") < phase5.index("`gh workflow list --all`")


def test_manifest_distributes_only_the_renamed_workflow() -> None:
    workflows = [path for path in include_paths() if path.startswith(".github/workflows/")]
    assert workflows == [".github/workflows/local-quality-gate.yml"]


# --- アプリのテストの置き場と、U5 からの申し送り ------------------------------


def test_app_test_location_is_defined_where_the_layout_is_decided() -> None:
    text = SWITCH.read_text(encoding="utf-8")
    guide = section(text, "\n## アプリのテストの置き場\n", "\n## 付録")
    assert "**Python のアプリのテストは `tests/app/` に置く。**" in guide
    assert "`conftest.py` は `tests/app/` 以下に置く" in guide
    assert "`__init__.py` を置かない" in guide
    used = {path.split("/")[1] for path in include_paths() if path.startswith("tests/")}
    assert {name for name in used if f"`{name}/`" not in guide} == set()
    # 配置は、切り替え手順より先に setup-project のスキルで決まる
    template = STRUCTURE_TEMPLATE.read_text(encoding="utf-8")
    assert "`tests/app/` に読み替える" in template


def test_rollout_does_not_call_the_default_devcontainer_aws_specific() -> None:
    text = ROLLOUT.read_text(encoding="utf-8")
    assert "AWS" not in text
    assert "platform-harnessのdevcontainer（中立な既定）" in text


def test_ruff_has_no_per_file_exceptions() -> None:
    data = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    assert "per-file-ignores" not in data["tool"]["ruff"]["lint"]
