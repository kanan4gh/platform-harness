"""add-feature の手順・tasklist テンプレート・見本の構造を確かめる。

チェックボックスは実装・4段検証・振り返りの3フェーズだけに置き、
状態遷移・最終品質ゲート・PRは手順が管理する。
"""

import importlib.util
import re
import sys
from pathlib import Path
from types import ModuleType

ROOT = Path(__file__).parents[2]
NEUTRAL = ROOT / "docs" / "procedures" / "add-feature.md"
CLAUDE_ADAPTER = ROOT / ".claude" / "commands" / "add-feature.md"
TEMPLATES_DIR = ROOT / "docs" / "procedures" / "templates"
TEMPLATE = TEMPLATES_DIR / "tasklist.md"
EXAMPLE_DIR = ROOT / ".steering" / "example"

STEP_HEADING_PATTERN = re.compile(r"^## ステップ([\d.]+)", re.MULTILINE)
FULLWIDTH_ANNOTATION = re.compile(r"（.*$")
PLACEHOLDER = re.compile(r"\{[^{}\n]+\}")
PHASE_NUMBER = re.compile(r"^フェーズ\d+: ")


def load_script(name: str) -> ModuleType:
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def step_section(path: Path, number: str) -> str:
    """`## ステップ{number}:` 見出しから次の `## ` 見出し直前までを切り出す。"""
    lines = path.read_text(encoding="utf-8").splitlines()
    heading = f"## ステップ{number}:"
    starts = [i for i, line in enumerate(lines) if line.startswith(heading)]
    assert len(starts) == 1, f"{path.name}: {heading} が1つだけ存在するはず"
    start = starts[0]
    for end in range(start + 1, len(lines)):
        if lines[end].startswith("## "):
            return "\n".join(lines[start:end])
    return "\n".join(lines[start:])


def assert_in_order(text: str, markers: tuple[str, ...]) -> None:
    """markers が text 内でこの順に現れることを確認する。"""
    positions: list[int] = []
    for marker in markers:
        found = text.find(marker)
        assert found >= 0, f"{marker!r} が見つかりません"
        positions.append(found)
    assert positions == sorted(positions), f"順序が崩れています: {markers}"


def test_neutral_step_sequence_and_claude_approval_binding() -> None:
    sequence = STEP_HEADING_PATTERN.findall(NEUTRAL.read_text(encoding="utf-8"))
    assert sequence == ["0", "1", "2", "3", "4", "4.5", "5", "6", "7", "8"]

    adapter = CLAUDE_ADAPTER.read_text(encoding="utf-8")
    procedure_link = f"](../../{NEUTRAL.relative_to(ROOT).as_posix()})"
    assert procedure_link in adapter.split("## ", 1)[0]
    approval = step_section(CLAUDE_ADAPTER, "4.5")
    assert_in_order(approval, ("`EnterPlanMode`", "`ExitPlanMode`", "`AskUserQuestion`"))


def test_step5_loop_ends_with_the_implementation_phase() -> None:
    """ステップ5の終了条件を全フェーズに広げると、検証と振り返りを先取りしてしまう。"""
    lines = step_section(NEUTRAL, "5").splitlines()
    conditions = [line for line in lines if "全タスク" in line and "`[x]`" in line]
    assert conditions and all("実装フェーズの全タスク" in line for line in conditions)
    checks = [line for line in lines if "未完了タスク" in line and "`[ ]`" in line]
    assert checks and all("実装フェーズ" in line for line in checks)


def test_template_phase_headings_declare_their_owning_step() -> None:
    text = TEMPLATE.read_text(encoding="utf-8")
    assert text.count("（実装フェーズ / ステップ5）") >= 1
    assert_in_order(
        text,
        (
            "（実装フェーズ / ステップ5）",
            "## フェーズ3: 4段検証（ステップ6）",
            "## フェーズ4: 振り返りとドキュメント更新（ステップ7）",
        ),
    )
    assert "最終品質ゲート（add-feature ステップ8で消化）" not in text
    verification = text[text.index("## フェーズ3: ") : text.index("## フェーズ4: ")]
    assert re.findall(r"(?m)^- \[ \] 段(\d)", verification) == ["1", "2", "3", "4"]


def test_template_keeps_procedural_actions_out_of_checkboxes() -> None:
    text = TEMPLATE.read_text(encoding="utf-8")
    checkbox_lines = [line for line in text.splitlines() if "- [ ]" in line]
    assert checkbox_lines, "テンプレートにチェックボックスが必要"
    for procedural_action in ("steering_state.py finish", "最終品質ゲート", "コミット", "PR作成"):
        assert all(procedural_action not in line for line in checkbox_lines)


def test_claude_adapter_does_not_depend_on_a_specific_verify_skill() -> None:
    """特定のビルトインスキルへの依存が、検証漏れ(スキップ)の根本原因だった。"""
    text = CLAUDE_ADAPTER.read_text(encoding="utf-8")
    assert "Skill('verify')" not in text
    assert "`verify` / `code-review`" not in text
    stage2_line = next(
        line for line in step_section(CLAUDE_ADAPTER, "6").splitlines()
        if line.startswith("- **段2**:")
    )
    assert "`Bash`" in stage2_line


def heading_stems(text: str) -> list[str]:
    """`## ` 見出しの語幹。

    フェーズ見出しは番号だけを除き、消化ステップの注記(「（実装フェーズ / ステップ5）」等)を残す
    (注記まで除くと `{フェーズ名}` が任意の見出しに一致し、フェーズの欠落を検出できない)。
    それ以外の見出しは全角括弧の説明注記を除く。
    """
    stems: list[str] = []
    for line in text.splitlines():
        if not line.startswith("## "):
            continue
        heading = line[3:].strip()
        if PHASE_NUMBER.match(heading):
            stems.append(PHASE_NUMBER.sub("", heading))
        else:
            stems.append(FULLWIDTH_ANNOTATION.sub("", heading).strip())
    return stems


def test_example_steering_follows_the_current_templates() -> None:
    """見本はテンプレートの `##` 見出しを網羅する(実装フェーズの数・名前は自由)。"""
    for name in ("requirements.md", "design.md", "tasklist.md"):
        template_stems = heading_stems((TEMPLATES_DIR / name).read_text(encoding="utf-8"))
        example_text = (EXAMPLE_DIR / name).read_text(encoding="utf-8")
        example_stems = heading_stems(example_text)
        for stem in template_stems:
            pattern = re.compile(
                "".join(
                    ".+" if PLACEHOLDER.fullmatch(part) else re.escape(part)
                    for part in re.split(r"(\{[^{}\n]+\})", stem)
                    if part
                )
            )
            assert any(pattern.fullmatch(s) for s in example_stems), (
                f"example/{name} にテンプレートの見出し「{stem}」がない"
            )
        assert not PLACEHOLDER.search(example_text), f"example/{name} に未記入のプレースホルダ"


def test_example_tasklist_has_a_valid_work_state() -> None:
    lint = load_script("steering_lint")
    state = lint.parse_task_state((EXAMPLE_DIR / "tasklist.md").read_text(encoding="utf-8"))
    assert state.error is None
    assert state.value in lint.VALID_STATES
