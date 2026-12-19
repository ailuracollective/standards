#!/usr/bin/env python3
"""Tests for the agent skill format check."""

import pytest

from cli.contract.skills import validate_skills
from cli.paths import REPO_ROOT

VALID = """---
name: example
description: Do a thing.
license: MIT
metadata:
  author: Ailura
---

# Do the thing

Step one.
"""


def write_skill(root, text=VALID, name="example", extra=None):
    skill_dir = root / ".agents" / "skills" / name
    skill_dir.mkdir(parents=True, exist_ok=True)
    (skill_dir / "SKILL.md").write_text(text, encoding="utf-8")
    if extra:
        (skill_dir / extra).mkdir()


def test_repository_skills_pass():
    assert validate_skills(REPO_ROOT) == []


@pytest.mark.parametrize(
    ("text", "fragment"),
    [
        ("# No frontmatter\n", "frontmatter"),
        ("---\nname: example\n---\nBody.\n", "description"),
        ("---\nname: other\ndescription: Do it.\n---\nBody.\n", "directory"),
        ("---\nname: Example\ndescription: Do it.\n---\nBody.\n", "lowercase"),
        ("---\nname: example\ndescription: Do it.\nauthor: Ailura\n---\nBody.\n", "metadata"),
        ("---\nname: example\ndescription: Do it.\nmetadata: Ailura\n---\nBody.\n", "mapping"),
        ("---\nname: example\ndescription: Do it. Use when needed.\n---\nBody.\n", "when_to_use"),
        ("---\nname: example\ndescription: Do it.\n---\n", "empty body"),
        ("---\nname: example\ndescription: Do it.\n---\n" + ("line\n" * 500), "500 lines"),
        ("---\nname: example\ndescription: Do it.\n----\nBody.\n", "frontmatter"),
        ("---\nname: example\ndescription: Do it.\ncompatibility: 2026-99-99\n---\nBody.\n", "frontmatter"),
        ("---\nname: example\ndescription: " + ("x" * 1537) + "\n---\nBody.\n", "exceed"),
    ],
)
def test_skill_problems_are_reported(tmp_path, text, fragment):
    write_skill(tmp_path, text)
    errors = validate_skills(tmp_path)
    assert any(fragment in error for error in errors)


def test_unexpected_entry_is_reported(tmp_path):
    write_skill(tmp_path, extra="docs")
    errors = validate_skills(tmp_path)
    assert any("unexpected entry docs" in error for error in errors)


def test_non_string_key_is_reported(tmp_path):
    write_skill(tmp_path, "---\nname: example\ndescription: Do it.\n1: value\n---\nBody.\n")
    errors = validate_skills(tmp_path)
    assert any("keys must be strings" in error for error in errors)


def test_long_compatibility_is_reported(tmp_path):
    text = VALID.replace("license: MIT", f"compatibility: {'x' * 501}\nlicense: MIT")
    write_skill(tmp_path, text)
    errors = validate_skills(tmp_path)
    assert any("compatibility exceeds" in error for error in errors)


def test_long_listing_text_is_reported(tmp_path):
    text = VALID.replace("description: Do a thing.", f"description: {'x' * 1500}")
    text = text.replace("license: MIT", "when_to_use: " + "y" * 100 + "\nlicense: MIT")
    write_skill(tmp_path, text)
    errors = validate_skills(tmp_path)
    assert any("when_to_use exceed" in error for error in errors)


def test_missing_skill_file_is_reported(tmp_path):
    (tmp_path / ".agents" / "skills" / "empty").mkdir(parents=True)
    errors = validate_skills(tmp_path)
    assert any("has no SKILL.md" in error for error in errors)


def test_skill_file_must_be_a_file(tmp_path):
    (tmp_path / ".agents" / "skills" / "example" / "SKILL.md").mkdir(parents=True)
    errors = validate_skills(tmp_path)
    assert any("is not a file" in error for error in errors)
