#!/usr/bin/env python3
"""Tests for the portable agent guidance check."""

import pytest

from cli.contract.guidance import GUIDANCE_HEADING, validate_agent_guidance
from cli.paths import REPO_ROOT

VALID = f"{GUIDANCE_HEADING}\n\nPortable rules; optional integrations require GitHub Actions when absent.\n"


def write_guidance(root, agents=VALID, docs=VALID, skill=VALID):
    (root / "AGENTS.template.md").write_text(agents, encoding="utf-8")
    (root / "docs").mkdir(exist_ok=True)
    (root / "docs" / "architecture.md").write_text(docs, encoding="utf-8")
    skill_dir = root / ".agents" / "skills" / "issue-writing"
    skill_dir.mkdir(parents=True)
    (skill_dir / "SKILL.md").write_text(skill, encoding="utf-8")


def test_repository_guidance_passes():
    assert validate_agent_guidance(REPO_ROOT) == []


@pytest.mark.parametrize(
    ("target", "text", "fragment"),
    [
        ("agents", "# AGENTS.md\n", "AGENTS.template.md"),
        ("docs", f"{GUIDANCE_HEADING}\n\nPortable optional advice.\n", "prerequisites"),
        ("skill", "# Write\n", "SKILL.md"),
    ],
)
def test_guidance_problems_are_reported(tmp_path, target, text, fragment):
    write_guidance(tmp_path, **{target: text})
    errors = validate_agent_guidance(tmp_path)
    assert any(fragment in error for error in errors)
