#!/usr/bin/env python3
"""Tests for the workflow validator, run against temporary workflow trees."""

# Pytest injects fixtures as arguments with the same name.
# pylint: disable=redefined-outer-name

import textwrap

import pytest

from cli.paths import REPO_ROOT
from cli.workflows.checks import validate

BASE_WORKFLOW = """
---
name: test
"on": [push]
permissions: {}
jobs:
  build:
    runs-on: ubuntu-latest
    timeout-minutes: 10
    steps:
      - uses: actions/checkout@v7
        with:
          persist-credentials: false
"""

CALLED_WORKFLOW = """
---
name: called
"on":
  workflow_call:
permissions: {}
jobs:
  noop:
    runs-on: ubuntu-latest
    timeout-minutes: 10
    steps:
      - run: "true"
"""


@pytest.fixture
def root(tmp_path):
    (tmp_path / ".github" / "workflows").mkdir(parents=True)
    return tmp_path


def write(root, name, content):
    path = root / ".github" / "workflows" / name
    path.write_text(textwrap.dedent(content).lstrip("\n"), encoding="utf-8")
    return path


def errors(root):
    return validate(root)


def assert_error(root, fragment):
    found = errors(root)
    assert any(fragment in error for error in found), f"{fragment!r} not in {found!r}"


def test_current_repository_passes():
    assert validate(REPO_ROOT) == []


def test_valid_workflow_passes(root):
    write(root, "test.yml", BASE_WORKFLOW)
    assert errors(root) == []


@pytest.mark.parametrize(
    ("old", "new", "fragment"),
    [
        ("    timeout-minutes: 10\n", "", "missing or invalid timeout-minutes"),
        ("timeout-minutes: 10", "timeout-minutes: 0", "missing or invalid timeout-minutes"),
        (
            "        with:\n          persist-credentials: false\n",
            "",
            "must set persist-credentials: false",
        ),
        (
            "persist-credentials: false",
            "persist-credentials: true",
            "must set persist-credentials: false",
        ),
        ("permissions: {}\n", "", "missing top-level permissions"),
        ("actions/checkout@v7", "actions/checkout@main", "not the moving 'main' branch"),
        (
            "actions/checkout@v7",
            "./.github/actions/missing",
            "local reference './.github/actions/missing' does not exist",
        ),
    ],
)
def test_base_workflow_violation_is_reported(root, old, new, fragment):
    write(root, "test.yml", BASE_WORKFLOW.replace(old, new))
    assert_error(root, fragment)


def test_reusable_workflow_job_needs_no_timeout(root):
    write(root, "called.yml", CALLED_WORKFLOW)
    write(
        root,
        "test.yml",
        """
        ---
        name: test
        "on": [push]
        permissions: {}
        jobs:
          call:
            uses: ./.github/workflows/called.yml
        """,
    )
    assert errors(root) == []


def test_missing_local_reusable_workflow_is_reported(root):
    write(
        root,
        "test.yml",
        """
        ---
        name: test
        "on": [push]
        permissions: {}
        jobs:
          call:
            uses: ./.github/workflows/missing.yml
        """,
    )
    assert_error(root, "reusable workflow './.github/workflows/missing.yml' does not exist")


def test_local_workflow_without_workflow_call_is_reported(root):
    write(root, "called.yml", BASE_WORKFLOW)
    write(
        root,
        "test.yml",
        """
        ---
        name: test
        "on": [push]
        permissions: {}
        jobs:
          call:
            uses: ./.github/workflows/called.yml
        """,
    )
    assert_error(root, "does not declare workflow_call")


def test_local_action_without_action_file_is_reported(root):
    (root / ".github" / "actions" / "empty").mkdir(parents=True)
    write(
        root,
        "test.yml",
        BASE_WORKFLOW.replace("actions/checkout@v7", "./.github/actions/empty"),
    )
    assert_error(root, "local action './.github/actions/empty' has no action.yml")


def test_valid_local_action_passes(root):
    action = root / ".github" / "actions" / "ok"
    action.mkdir(parents=True)
    (action / "action.yml").write_text("name: ok\n", encoding="utf-8")
    write(
        root,
        "test.yml",
        BASE_WORKFLOW.replace("actions/checkout@v7", "./.github/actions/ok"),
    )
    assert errors(root) == []
