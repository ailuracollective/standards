#!/usr/bin/env python3
"""End-to-end tests for scripts/adopt.py, run against temporary directories."""

import subprocess
import sys
import tempfile
import textwrap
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


def snapshot(root):
    """Content and mtime of every regular file, to prove nothing was rewritten."""
    return {
        path.relative_to(root).as_posix(): (path.read_bytes(), path.stat().st_mtime_ns)
        for path in sorted(root.rglob("*"))
        if path.is_file() and not path.is_symlink()
    }


def make_source(root, manifest, files=None):
    """A minimal standards checkout: a manifest plus the artifacts it names."""
    manifest_path = root / ".ailura" / "standards" / "adoption.toml"
    manifest_path.parent.mkdir(parents=True)
    manifest_path.write_text(textwrap.dedent(manifest).lstrip("\n"))
    for relative, content in (files or {}).items():
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content)
    return root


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

    def test_write_and_check_are_mutually_exclusive(self):
        result = self.adopt("--write", "--check")
        self.assertEqual(result.returncode, 2)
        self.assertIn("mutually exclusive", result.stderr)

    def test_complete_adoption_is_reproducible(self):
        first = self.adopt("--write")
        self.assertEqual(first.returncode, 0, first.stderr)
        self.assertIn("copied", first.stdout)

        check = self.adopt("--check")
        self.assertEqual(check.returncode, 0, check.stdout)
        self.assertIn("Check passed", check.stdout)

        before = snapshot(self.target)
        second = self.adopt("--write")
        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertIn("0 copied, 0 updated, 0 left to reconcile", second.stdout)
        self.assertEqual(snapshot(self.target), before)

    def test_managed_drift_is_overwritten_and_check_is_read_only(self):
        self.adopt("--write")
        labels = self.target / ".github" / "workflows" / "labels.yml"
        source = labels.read_bytes()
        labels.write_bytes(source + b"# local edit\n")

        check = self.adopt("--check")
        self.assertEqual(check.returncode, 1)
        self.assertIn(".github/workflows/labels.yml", check.stdout)
        self.assertEqual(labels.read_bytes(), source + b"# local edit\n")

        write = self.adopt("--write")
        self.assertEqual(write.returncode, 0, write.stderr)
        self.assertEqual(labels.read_bytes(), source)
        self.assertEqual(self.adopt("--check").returncode, 0)

    def test_target_must_be_a_directory(self):
        missing = self.target / "missing"
        result = run_adopt(str(missing), "--check")
        self.assertEqual(result.returncode, 1)
        self.assertIn("target is not a directory", result.stderr)
        self.assertFalse(missing.exists())

        file_target = self.target / "file"
        file_target.write_text("not a directory\n")
        result = run_adopt(str(file_target), "--check")
        self.assertEqual(result.returncode, 1)
        self.assertIn("target is not a directory", result.stderr)
        self.assertEqual(file_target.read_text(), "not a directory\n")

    def test_target_inside_source_is_rejected(self):
        source = make_source(
            self.target / "source",
            """
            [[artifact]]
            name = "shared"
            path = "shared.txt"
            mode = "managed"
            """,
            {"shared.txt": "shared\n"},
        )
        for target in (source, source / "nested"):
            if target != source:
                target.mkdir()
            result = run_adopt(str(target), "--source", str(source), "--check")
            self.assertEqual(result.returncode, 1)
            self.assertIn("target is the standards source or inside it", result.stderr)

    def test_manifest_failure_leaves_target_untouched(self):
        source = make_source(
            self.target / "source",
            """
            [[artifact]]
            name = "missing"
            path = "missing.txt"
            mode = "managed"
            """,
        )
        target = self.target / "target"
        target.mkdir()
        result = run_adopt(str(target), "--source", str(source), "--write")
        self.assertEqual(result.returncode, 1)
        self.assertIn("does not exist", result.stderr)
        self.assertEqual(list(target.iterdir()), [])

    def test_manifest_path_escape_is_rejected(self):
        source = make_source(
            self.target / "source",
            """
            [[artifact]]
            name = "escape"
            path = "../outside.txt"
            mode = "managed"
            """,
        )
        target = self.target / "target"
        target.mkdir()
        result = run_adopt(str(target), "--source", str(source), "--write")
        self.assertEqual(result.returncode, 1)
        self.assertIn("must be relative and stay inside the repository", result.stderr)
        self.assertEqual(list(target.iterdir()), [])

    def test_conflicting_destination_is_reported_and_left_alone(self):
        conflict = self.target / ".github" / "workflows" / "policy.yml"
        conflict.mkdir(parents=True)
        result = self.adopt("--write")
        self.assertIn("CONFLICT .github/workflows/policy.yml", result.stdout)
        self.assertTrue(conflict.is_dir())
        self.assertTrue((self.target / ".github/workflows/labels.yml").is_file())

        check = self.adopt("--check")
        self.assertEqual(check.returncode, 1)
        self.assertIn("CONFLICT .github/workflows/policy.yml", check.stdout)

    def test_symlinked_destination_cannot_escape_target(self):
        outside = Path(self.tmp.name) / "outside"
        outside.mkdir()
        destination = self.target / ".github" / "ISSUE_TEMPLATE"
        destination.parent.mkdir(parents=True)
        try:
            destination.symlink_to(outside, target_is_directory=True)
        except OSError:
            self.skipTest("symlinks are not available")
        result = self.adopt("--check")
        self.assertEqual(result.returncode, 1)
        self.assertIn("resolves outside the target", result.stdout)
        self.assertEqual(list(outside.iterdir()), [])


if __name__ == "__main__":
    unittest.main()
