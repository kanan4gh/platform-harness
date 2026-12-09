"""Structural contracts for the derived-project rollout catalog and procedure."""

import re
from pathlib import Path

ROOT = Path(__file__).parents[2]
CATALOG = ROOT / "docs" / "derived-projects.md"
PROCEDURE = ROOT / "docs" / "procedures" / "derived-project-rollout.md"
CATALOG_COLUMNS = (
    "Remote",
    "Repository URL",
    "Lineage evidence",
    "Harness generation",
    "Strategy",
    "Priority",
    "State",
    "Last source",
    "Last inspected",
    "Local caution",
    "Decision / next action",
)


def catalog_text() -> str:
    return CATALOG.read_text(encoding="utf-8")


def procedure_text() -> str:
    return PROCEDURE.read_text(encoding="utf-8")


def catalog_rows() -> list[dict[str, str]]:
    section = catalog_text().split("## 展開候補", maxsplit=1)[1].split(
        "## 重複ローカルコピーの除外", maxsplit=1
    )[0]
    lines = [line for line in section.splitlines() if line.startswith("|")]
    headers = tuple(cell.strip() for cell in lines[0].strip("|").split("|"))
    assert headers == CATALOG_COLUMNS
    return [
        dict(zip(headers, (cell.strip() for cell in line.strip("|").split("|")), strict=True))
        for line in lines[2:]
    ]


def outfit_manifest() -> dict[str, str]:
    section = procedure_text().split("### 初期manifest", maxsplit=1)[1].split(
        "### 移行順序", maxsplit=1
    )[0]
    lines = [line for line in section.splitlines() if line.startswith("|")]
    return {
        cells[0]: cells[1]
        for line in lines[2:]
        if len(cells := [cell.strip() for cell in line.strip("|").split("|")]) == 2
    }


def test_catalog_uses_remote_as_unique_key_and_defines_classifications() -> None:
    text = catalog_text()
    assert "一意キーは`OWNER/REPOSITORY`形式のGitHub remote" in text
    for value in ("direct-sync", "migrate-then-sync", "decision-required", "excluded"):
        assert value in text
    for field in ("Last source", "Last inspected", "Local caution", "Decision / next action"):
        assert field in text


def test_every_catalog_row_has_unique_remote_and_required_values() -> None:
    rows = catalog_rows()
    remotes = [row["Remote"].strip("`") for row in rows]
    assert len(remotes) == len(set(remotes))
    assert all(re.fullmatch(r"[\w.-]+/[\w.-]+", remote) for remote in remotes)
    assert all(
        row["Repository URL"] == f"https://github.com/{remote}"
        for row, remote in zip(rows, remotes, strict=True)
    )

    allowed_generations = {
        "`current-neutral`",
        "`legacy-platform-claude`",
        "`legacy-sdd`",
        "`distribution-asset`",
    }
    allowed_strategies = {
        "`direct-sync`",
        "`migrate-then-sync`",
        "`decision-required`",
        "`excluded`",
    }
    allowed_states = {
        "`candidate`",
        "`approved`",
        "`planned`",
        "`in-progress`",
        "`verified`",
        "`synced`",
        "`on-hold`",
        "`decision-required`",
        "`excluded`",
    }
    assert all(row["Harness generation"] in allowed_generations for row in rows)
    assert all(row["Strategy"] in allowed_strategies for row in rows)
    assert all(row["State"] in allowed_states for row in rows)
    last_source_pattern = re.compile(
        r"^`(?:none|unknown \(investigate\)|v\d+\.\d+\.\d+ / [0-9a-f]{7,40})`$"
    )
    assert all(last_source_pattern.fullmatch(row["Last source"]) for row in rows)
    assert all(re.fullmatch(r"\d{4}-\d{2}-\d{2}", row["Last inspected"]) for row in rows)
    for row in rows:
        for field in ("Lineage evidence", "Last source", "Local caution", "Decision / next action"):
            assert row[field]


def test_catalog_defines_state_model_and_on_demand_boundary() -> None:
    text = catalog_text()
    for state in ("candidate", "approved", "planned", "in-progress", "verified", "synced"):
        assert state in text
    assert "ユーザーが対象remoteを明示" in text
    assert "候補登録だけで展開を開始しない" in text
    assert "複数remoteへの一括Issue・一括branch・一括PRも作らない" in text
    assert "`on-hold`は阻害要因をG0で裁定・解消" in text
    assert "`decision-required`は人の裁定を記録" in text
    assert "履歴を確定できない場合を`unknown (investigate)`" in text


def test_procedure_defines_unit_preflight_and_manifest() -> None:
    text = procedure_text()
    assert "1 platform-harness release × 1 GitHub remote × 1 feature branch × 1 PR" in text
    for value in (
        "対象remote",
        "default branch / OID",
        "dirty / ahead / behind",
        "同期元: platform-harness",
        "作業隔離",
    ):
        assert value in text
    for category in (
        "Preserve",
        "Replace from canonical",
        "Add from canonical",
        "Merge manually",
        "Exclude",
    ):
        assert category in text


def test_preflight_fixes_remote_freshness_and_concurrency_contracts() -> None:
    text = procedure_text()
    for contract in (
        "archive / template状態",
        "remote-tracking refをfetchした日時・方法とcommit OID",
        "active Issue / PR / branch",
        "同期元platform-harness release tagとcommit",
        "clean worktreeまたはclean clone",
    ):
        assert contract in text
    assert "G0で既存PRをマージする、破棄する、新移行へ引き継ぐ" in text
    assert "引継ぎを選んだ後のファイル単位の統合方法だけをG2" in text


def test_procedure_defines_bootstrap_authority_and_handoff() -> None:
    text = procedure_text()
    assert "旧Claude専用ハーネスの通常実行者はClaude Code" in text
    assert "ユーザーがG0とG1で承認した本展開手順" in text
    assert "bootstrap executor" in text
    assert "旧ハーネスを実行したことにしない" in text
    assert "Authority handoff" in text
    assert "新しい`AGENTS.md`と対象エージェント用アダプタ" in text


def test_procedure_protects_dirty_worktrees_and_target_history() -> None:
    text = procedure_text()
    assert "dirtyな既存checkoutを清掃・stash・上書きして移行を始めない" in text
    assert "clean worktreeまたはclean clone" in text
    assert "対象リポジトリ内に独立Issue・steering・feature branch" in text
    assert "プロダクトの情報（永続的ドキュメント）、技術スタック固有層" in text


def test_procedure_requires_local_and_interactive_validation_without_paid_automation() -> None:
    text = procedure_text()
    assert "local_quality_gate.py" in text
    assert "人がIDEまたは対話型CLI受け入れ" in text
    assert "GitHub Actions自動runと有料LLM headless mode起動が0件" in text
    assert "従量課金型headless mode" in text
    assert "`.kiro/hooks/state/`" not in outfit_manifest()["Add from canonical"]


def test_platform_issue_does_not_modify_derived_project() -> None:
    text = procedure_text()
    assert "outfit-studio本体を変更しない" in text
    assert "実展開はoutfit-studio側の独立Issue" in text
