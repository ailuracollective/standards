#!/usr/bin/env python3
"""Tests for scripts/validate_workflows.py, run against temporary workflow trees."""

import importlib.util
import tempfile
import textwrap
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPT = REPO_ROOT / "scripts" / "validate_workflows.py"

SPEC = importlib.util.spec_from_file_location("validate_workflows", SCRIPT)
VALIDATE_WORKFLOWS = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(VALIDATE_WORKFLOWS)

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


class ValidateWorkflowsTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.workflows = self.root / ".github" / "workflows"
        self.workflows.mkdir(parents=True)

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, name, content):
        path = self.workflows / name
        path.write_text(textwrap.dedent(content).lstrip("\n"), encoding="utf-8")
        return path

    def errors(self):
        return VALIDATE_WORKFLOWS.validate(self.root)

    def assert_error(self, fragment):
        self.assertTrue(
            any(fragment in error for error in self.errors()),
            f"{fragment!r} not in {self.errors()!r}",
        )

    def test_current_repository_passes(self):
        self.assertEqual(VALIDATE_WORKFLOWS.validate(REPO_ROOT), [])

    def test_valid_workflow_passes(self):
        self.write("test.yml", BASE_WORKFLOW)
        self.assertEqual(self.errors(), [])

    def test_missing_timeout_is_reported(self):
        self.write("test.yml", BASE_WORKFLOW.replace("    timeout-minutes: 10\n", ""))
        self.assert_error("missing or invalid timeout-minutes")

    def test_invalid_timeout_is_reported(self):
        self.write("test.yml", BASE_WORKFLOW.replace("timeout-minutes: 10", "timeout-minutes: 0"))
        self.assert_error("missing or invalid timeout-minutes")

    def test_reusable_workflow_job_needs_no_timeout(self):
        self.write("called.yml", CALLED_WORKFLOW)
        self.write(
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
        self.assertEqual(self.errors(), [])

    def test_checkout_must_not_persist_credentials(self):
        self.write(
            "test.yml",
            BASE_WORKFLOW.replace(
                "        with:\n          persist-credentials: false\n", ""
            ),
        )
        self.assert_error("must set persist-credentials: false")

    def test_checkout_persisting_credentials_is_reported(self):
        self.write(
            "test.yml",
            BASE_WORKFLOW.replace("persist-credentials: false", "persist-credentials: true"),
        )
        self.assert_error("must set persist-credentials: false")

    def test_missing_top_level_permissions_is_reported(self):
        self.write("test.yml", BASE_WORKFLOW.replace("permissions: {}\n", ""))
        self.assert_error("missing top-level permissions")

    def test_moving_action_branch_is_reported(self):
        self.write("test.yml", BASE_WORKFLOW.replace("actions/checkout@v7", "actions/checkout@main"))
        self.assert_error("not the moving 'main' branch")

    def test_missing_local_reusable_workflow_is_reported(self):
        self.write(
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
        self.assert_error("reusable workflow './.github/workflows/missing.yml' does not exist")

    def test_local_workflow_without_workflow_call_is_reported(self):
        self.write("called.yml", BASE_WORKFLOW)
        self.write(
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
        self.assert_error("does not declare workflow_call")

    def test_missing_local_action_is_reported(self):
        self.write(
            "test.yml",
            BASE_WORKFLOW.replace(
                "actions/checkout@v7", "./.github/actions/missing"
            ),
        )
        self.assert_error("local reference './.github/actions/missing' does not exist")

    def test_local_action_without_action_file_is_reported(self):
        (self.root / ".github" / "actions" / "empty").mkdir(parents=True)
        self.write(
            "test.yml",
            BASE_WORKFLOW.replace("actions/checkout@v7", "./.github/actions/empty"),
        )
        self.assert_error("local action './.github/actions/empty' has no action.yml")

    def test_valid_local_action_passes(self):
        action = self.root / ".github" / "actions" / "ok"
        action.mkdir(parents=True)
        (action / "action.yml").write_text("name: ok\n", encoding="utf-8")
        self.write(
            "test.yml",
            BASE_WORKFLOW.replace("actions/checkout@v7", "./.github/actions/ok"),
        )
        self.assertEqual(self.errors(), [])


if __name__ == "__main__":
    unittest.main()
