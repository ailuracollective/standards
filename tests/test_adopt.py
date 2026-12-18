#!/usr/bin/env python3
"""End-to-end tests for scripts/adopt.py, run against temporary directories."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPT = REPO_ROOT / "scripts" / "adopt.py"


def run_adopt(*args):
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        check=False, capture_output=True,
        text=True,
    )


class ManifestTest(unittest.TestCase):
    def test_check_source(self):
        result = run_adopt("--check-source")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Adoption manifest OK", result.stdout)

    def test_list(self):
        result = run_adopt("--list")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("issue-forms", result.stdout)
        self.assertIn("opt-in", result.stdout)


class AdoptTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.target = Path(self.tmp.name) / "target"
        self.target.mkdir()

    def tearDown(self):
        self.tmp.cleanup()

    def adopt(self, *args):
        return run_adopt(str(self.target), *args)

    def test_check_reports_missing_without_writing(self):
        result = self.adopt("--check")
        self.assertEqual(result.returncode, 1)
        self.assertIn("Check failed", result.stdout)
        self.assertFalse((self.target / ".github").exists())

    def test_write_copies_the_core_set(self):
        result = self.adopt("--write")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((self.target / ".github/ISSUE_TEMPLATE/feat.yml").exists())
        self.assertTrue((self.target / ".github/ISSUE_TEMPLATE/config.yml").exists())
        self.assertTrue((self.target / ".github/PULL_REQUEST_TEMPLATE/feat.md").exists())
        self.assertTrue((self.target / ".github/workflows/policy.yml").exists())
        self.assertTrue((self.target / ".github/workflows/labels.yml").exists())
        self.assertTrue((self.target / "AGENTS.md").exists())
        # Opt-in artifacts stay out unless selected.
        self.assertFalse((self.target / ".github/workflows/ci.yml").exists())
        self.assertFalse((self.target / ".github/workflows/standard-sync.yml").exists())

    def test_opt_in(self):
        result = self.adopt("--write", "--opt-in", "standard-sync-workflow")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((self.target / ".github/workflows/standard-sync.yml").exists())

    def test_check_passes_after_write(self):
        self.adopt("--write")
        result = self.adopt("--check")
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("Check passed", result.stdout)

    def test_managed_drift_fails_check(self):
        self.adopt("--write")
        labels = self.target / ".github/workflows/labels.yml"
        labels.write_text(labels.read_text() + "\n# local edit\n")
        result = self.adopt("--check")
        self.assertEqual(result.returncode, 1)
        self.assertIn("update", result.stdout)

    def test_reconciled_drift_is_reported_not_written(self):
        self.adopt("--write")
        agents = self.target / "AGENTS.md"
        agents.write_text(agents.read_text() + "\nlocal fact\n")

        result = self.adopt("--check")
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("reconcile", result.stdout)

        self.adopt("--write")
        self.assertIn("local fact", agents.read_text())

        self.adopt("--write", "--apply-reconciled")
        self.assertNotIn("local fact", agents.read_text())

    def test_extra_files_are_not_deleted(self):
        extra = self.target / ".github/ISSUE_TEMPLATE/local.yml"
        extra.parent.mkdir(parents=True)
        extra.write_text("name: local\n")
        self.adopt("--write")
        self.assertTrue(extra.exists())

    def test_unknown_opt_in(self):
        result = self.adopt("--opt-in", "nope", "--check")
        self.assertEqual(result.returncode, 1)
        self.assertIn("unknown opt-in", result.stderr)

    def test_apply_reconciled_requires_write(self):
        result = self.adopt("--apply-reconciled")
        self.assertEqual(result.returncode, 2)


if __name__ == "__main__":
    unittest.main()
