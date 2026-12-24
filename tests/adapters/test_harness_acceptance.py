"""対話型受け入れ手順の、無課金と権限の境界を確かめる。"""

import re
from pathlib import Path

ROOT = Path(__file__).parents[2]
PROCEDURE = ROOT / "docs" / "procedures" / "harness-acceptance.md"


def section(text: str, heading: str, next_heading: str) -> str:
    start = text.index(f"## {heading}")
    end = text.index(f"## {next_heading}", start)
    return text[start:end]


def test_acceptance_forbids_metered_headless_modes() -> None:
    text = PROCEDURE.read_text(encoding="utf-8")
    conditions = section(text, "実施条件", "権限モードの中立化")
    assert "従量課金型headless modeを使わない" in conditions
    assert "Claude Codeのprint mode" in conditions
    assert "Codexの非対話exec mode" in conditions
    for name in (
        "add-feature.md", "derived-project-rollout.md", "distill.md", "template-distribution.md"
    ):
        other = (PROCEDURE.parent / name).read_text(encoding="utf-8")
        assert re.search(r"headless mode[^。\n]*(使わない|必須経路にしない)", other), name


def test_acceptance_observes_real_approval_boundaries_and_leaves_no_trust() -> None:
    """起動前に既定の権限へ戻し、観察の後に信頼を消さないと、次回の境界を観察できない。"""
    text = PROCEDURE.read_text(encoding="utf-8")
    headings = re.findall(r"(?m)^## (.+)$", text)
    order = [headings.index(h) for h in ("権限モードの中立化", "Claude Code", "判定", "後片付け")]
    assert order == sorted(order)
    assert "権限モードが既定" in section(text, "実施条件", "権限モードの中立化")
    neutralization = section(text, "権限モードの中立化", "add-feature ステップ8-Bとの接続")
    for harness, setting in (
        ("Claude Code", "`--permission-mode manual`"),
        ("Codex", "`trust_level`"),
        ("Kiro", "`allowedTools`"),
    ):
        assert re.search(rf"(?m)^\| {harness} \| .*{setting}", neutralization), harness
    assert "`--sandbox read-only`" in neutralization
    assert re.search(r"未中立.*合格.*しない", neutralization)
    assert re.search(r"(?m)^\d+\. .*信頼.*削除", section(text, "後片付け", "誤起動時"))
