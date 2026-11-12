from __future__ import annotations

from pathlib import Path

import pytest

from soul.parse import parse_markdown

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"
DOCUMENTS = sorted(path for path in EXAMPLES.rglob("*.md") if path.name != "README.md" and "showcase-inline" not in path.parts)
EDGE_CASES = "07-edge-cases.md"


@pytest.mark.parametrize("path", DOCUMENTS, ids=lambda path: path.name)
def test_example_parses(path: Path) -> None:
    document = parse_markdown(path.read_text(encoding="utf-8"))

    if path.name == EDGE_CASES:
        # Deliberate: an unknown directive and an unknown option.
        assert len(document.warnings) == 2
        assert any("sparkle" in warning for warning in document.warnings)
        assert any("unknown option 'glow'" in warning for warning in document.warnings)
    else:
        assert document.warnings == ()


@pytest.mark.parametrize("path", DOCUMENTS, ids=lambda path: path.name)
def test_example_renders_text(path: Path) -> None:
    from tests.support import render

    output, _, _ = render(path.read_text(encoding="utf-8"), instant=True, width=80)

    assert any(line.strip() for line in output.lines)


def test_showcase_has_an_index() -> None:
    index = EXAMPLES / "showcase" / "README.md"
    assert index.is_file()
    assert "Showcase" in index.read_text(encoding="utf-8")
