"""Kiroアダプタの構造と、Codex・Kiroの中立手順への参照を検証する。"""

import json
import re
from pathlib import Path

ROOT = Path(__file__).parents[2]
KIRO = ROOT / ".kiro"

SKILL_PROCEDURES = {
    "steering": "docs/procedures/steering.md",
    "add-feature": "docs/procedures/add-feature.md",
    "setup-project": "docs/procedures/setup-project.md",
    "review-docs": "docs/procedures/review-docs.md",
    "distill": "docs/procedures/distill.md",
}

AGENT_PROCEDURES = {
    "doc-reviewer.md": "docs/procedures/review-docs.md",
    "implementation-validator.md": "docs/procedures/validate-implementation.md",
}


def frontmatter(text: str) -> str:
    match = re.match(r"\A---\n(.*?)\n---\n", text, re.DOTALL)
    assert match is not None
    return match.group(1)


def field(metadata: str, name: str) -> str:
    match = re.search(rf"^{re.escape(name)}:\s*(.+)$", metadata, re.MULTILINE)
    assert match is not None
    return match.group(1).strip()


def test_all_kiro_skills_have_valid_metadata_and_procedure_reference() -> None:
    for skill_name, procedure in SKILL_PROCEDURES.items():
        path = KIRO / "skills" / skill_name / "SKILL.md"
        text = path.read_text(encoding="utf-8")
        metadata = frontmatter(text)
        assert field(metadata, "name") == skill_name
        assert 0 < len(field(metadata, "description")) <= 1024
        assert procedure in text
        assert "Codexアダプタ" not in text


def test_ide_subagents_are_read_only_and_reference_neutral_procedures() -> None:
    for filename, procedure in AGENT_PROCEDURES.items():
        text = (KIRO / "agents" / filename).read_text(encoding="utf-8")
        metadata = frontmatter(text)
        assert field(metadata, "name") == filename.removesuffix(".md")
        assert field(metadata, "tools") == "[read]"
        assert procedure in text


def test_cli_sdd_agent_inherits_core_resources_and_configures_controls() -> None:
    config = json.loads((KIRO / "agents" / "sdd.json").read_text(encoding="utf-8"))
    assert config["name"] == "sdd"
    assert "resources" not in config
    assert config["tools"] == ["read", "write", "shell", "subagent"]
    assert config["allowedTools"] == ["read"]
    assert "hooks" not in config
    assert not (KIRO / "hooks" / "check_tasklist_complete.py").exists()


def test_codex_and_kiro_follow_the_procedures_and_the_approval_gate() -> None:
    for skills in (ROOT / ".agents" / "skills", KIRO / "skills"):
        for skill_name, procedure in SKILL_PROCEDURES.items():
            assert procedure in (skills / skill_name / "SKILL.md").read_text(encoding="utf-8")
        add_feature = (skills / "add-feature" / "SKILL.md").read_text(encoding="utf-8")
        assert re.search(r"(?m)^- .*ステップ4\.5.*承認ゲート.*回答を待つ", add_feature), skills
        assert "/agents/implementation-validator." in add_feature
        setup = (skills / "setup-project" / "SKILL.md").read_text(encoding="utf-8")
        assert re.search(r"ステップ0〜7.*承認ゲート.*承認済みドキュメントの訂正", setup), skills
