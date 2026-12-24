"""スキルの例が、AGENTS.md と外部自動化ポリシーに反する既定を書かない契約。

スキルの例は、そのまま派生プロジェクトの永続ドキュメントになる
(https://github.com/kanan4gh/project-uroboros-neo/issues/54、同 issues/58)。
単純な検索なので、否定の説明でも検査語を使うと落ちる。避けた言い回しにする。
"""

import re
from pathlib import Path

ROOT = Path(__file__).parents[2]
SKILL_ROOTS = (".claude/skills", ".agents/skills", ".kiro/skills")

VIOLATION = re.compile(
    r"""(?mix)
    git\s*-?\s*flow\s*を?\s*(?:採用|推奨)
    | (?<![a-z0-9_-])develop(?![a-z0-9_-])                    # 統合用ブランチ
    | TaskPriority | PriorityEstimator | --priority(?![\w-])  # 今は importance(重要度)
    | 優先度\s*[(（]\s*高
    # GitHub Actions のトリガーは、手動実行だけを例にする
    | ^[ \t]*["']?on["']?[ \t]*:(?!\s*(?:\#.*\n\s*)?["']?workflow_dispatch\b)
    | ^(?P<indent>[ \t]+)workflow_dispatch:.*\n(?:(?P=indent)[ \t]+.*\n)*(?P=indent)[\w"']
    """
)


def skill_texts() -> dict[str, str]:
    texts: dict[str, str] = {}
    for root in SKILL_ROOTS:
        paths = sorted((ROOT / root).rglob("*.md"))
        assert paths, root
        texts |= {str(p.relative_to(ROOT)): p.read_text(encoding="utf-8") for p in paths}
    return texts


def test_skills_do_not_default_to_norm_violations() -> None:
    assert [
        (name, match.group())
        for name, text in skill_texts().items()
        for match in VIOLATION.finditer(text)
    ] == []


def test_typescript_examples_are_marked_as_examples() -> None:
    examples = {name: text for name, text in skill_texts().items() if "```typescript" in text}
    assert examples
    assert [n for n, text in examples.items() if "既定の技術スタックではない" not in text] == []
