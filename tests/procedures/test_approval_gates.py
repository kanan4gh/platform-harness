"""承認ゲートと外部への書き込みの順序を、見出しと番号付きの手順で確かめる。

基準は docs/procedures/add-feature.md ステップ4の「契約テストの基準」にある。
説明文の内容は文書レビューで確かめ、ここには足さない。
"""

import re
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[2]
PROCEDURES = ROOT / "docs" / "procedures"
ADD_FEATURE = PROCEDURES / "add-feature.md"
SETUP = PROCEDURES / "setup-project.md"
ROLLOUT = PROCEDURES / "derived-project-rollout.md"
DISTRIBUTION = PROCEDURES / "template-distribution.md"
ACCEPTANCE = PROCEDURES / "harness-acceptance.md"
CLAUDE_SETUP = ROOT / ".claude" / "commands" / "setup-project.md"


def section(path: Path, heading: str) -> str:
    """`heading` で始まる見出しから、同じかより上位の次の見出しの直前まで。"""
    text = path.read_text(encoding="utf-8")
    starts = [m.start() for m in re.finditer(rf"(?m)^{re.escape(heading)}", text)]
    assert len(starts) == 1, f"{path.name}: {heading}"
    level = len(heading.split()[0])
    return re.split(rf"\n(?=#{{1,{level}}} )", text[starts[0] :], maxsplit=1)[0]


def steps(text: str) -> list[str]:
    """最初の番号付きの手順(字下げなし)。番号が1に戻る次の組は含めない。"""
    found: list[str] = []
    for number, body in re.findall(r"(?m)^(\d+)\. (.*)$", text):
        if int(number) != len(found) + 1:
            break
        found.append(body)
    return found


def assert_steps_in_order(text: str, *patterns: str) -> None:
    items = steps(text)
    positions: list[int] = []
    for pattern in patterns:
        found = [i for i, item in enumerate(items) if re.search(pattern, item)]
        assert found, f"手順がない: {pattern}"
        positions.append(found[0])
    assert positions == sorted(set(positions)), f"順序が崩れている: {patterns}"


def test_add_feature_waits_for_the_only_approval_gate() -> None:
    headings = re.findall(r"(?m)^#+ .*承認ゲート.*$", ADD_FEATURE.read_text(encoding="utf-8"))
    assert [heading.split(":")[0] for heading in headings] == ["## ステップ4.5"]
    assert_steps_in_order(section(ADD_FEATURE, "## ステップ4.5:"), "回答を待", "ステップ5へ")
    assert re.search(r"push[^。]*(行わない|しない)", section(ADD_FEATURE, "## ステップ5:"))


@pytest.mark.parametrize(
    ("path", "heading"),
    [
        (ADD_FEATURE, "### ステップ8-A"),
        (ADD_FEATURE, "### ステップ8-B"),
        (ACCEPTANCE, "## add-feature ステップ8-Bとの接続"),
    ],
)
def test_final_gate_precedes_push_and_pr(path: Path, heading: str) -> None:
    assert_steps_in_order(section(path, heading), r"^\*\*最終ゲート\*\*", r"push|PR\s*を?作成")


def test_setup_project_asks_before_editing_and_pushing() -> None:
    ask = r"ユーザーに.*(確認|回答|承認)"
    assert "回答を得てから" in section(SETUP, "## 承認ゲート")
    assert_steps_in_order(section(SETUP, "## 承認済みドキュメントの訂正"), ask, "編集し(?!ない)")
    assert_steps_in_order(
        section(SETUP, "## ステップ7:"), r"local_quality_gate\.py", ask, "ブランチをpush"
    )


def test_rollout_requires_human_gates_before_import() -> None:
    text = ROLLOUT.read_text(encoding="utf-8")
    phases = re.findall(r"(?m)^## フェーズ\d+: (.*)$", text)
    assert "G0" in phases[0] and "G1" in phases[1]
    assert next(i for i, phase in enumerate(phases) if "取り込み" in phase) > 1
    assert re.search(r"G1.*承認した後", steps(section(ROLLOUT, "## フェーズ1:"))[-1])
    for gate in ("G0", "G1", "G4"):
        assert re.search(rf"(?m)^\| {gate} [^|]*\| [^|]+ \|", section(ROLLOUT, "## 人による承認"))


def test_rollout_does_not_overwrite_uncommitted_work() -> None:
    text = section(ROLLOUT, "## 原則")
    assert re.search(r"(?m)^- dirty.*上書き.*ない", text)


def test_template_distribution_states_conditions_before_external_writes() -> None:
    text = DISTRIBUTION.read_text(encoding="utf-8")
    boundary = section(DISTRIBUTION, "## 実行禁止境界")
    conditions = " ".join(steps(boundary))
    assert "マージ済み" in conditions and "release" in conditions
    writes = re.findall(r"gh repo create|--method PATCH|\bpush -u", text)
    assert writes and not re.search("|".join(writes), text[: text.index(boundary) + len(boundary)])


def test_claude_adapter_binds_the_procedure_and_approval_tools() -> None:
    adapter = CLAUDE_SETUP.read_text(encoding="utf-8")
    procedure_link = f"](../../{SETUP.relative_to(ROOT).as_posix()})"
    assert procedure_link in adapter.split("\n\n")[2]
    assert "`Skill`" in adapter

    # 文書の承認・訂正と外部書き込みにつき、それぞれ独立したツール割り当てがある。
    approval_lines = [
        line for line in adapter.splitlines()
        if line.startswith("- **") and "`AskUserQuestion`" in line
    ]
    assert len(approval_lines) == 3
    asked, separator, _ = approval_lines[-1].partition("`gh pr create`")
    assert separator and "`AskUserQuestion`" in asked
