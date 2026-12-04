import contextlib
import importlib.util
import io
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = ROOT / "scripts" / "validate_adoption.py"
SPEC = importlib.util.spec_from_file_location("validate_adoption", MODULE_PATH)
assert SPEC is not None and SPEC.loader is not None
adoption = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(adoption)


def load(path):
    with path.open("rb") as stream:
        return tomllib.load(stream)


class AdoptionValidationTests(unittest.TestCase):
    def test_documented_manifest_examples_are_accepted(self):
        directory = ROOT / "examples" / "adoption" / "manifest"
        expected = {
            "mixed-language.toml",
            "node-single.toml",
            "node-workspace.toml",
            "python-single.toml",
            "python-workspace.toml",
            "rust-single.toml",
            "rust-workspace.toml",
        }
        paths = sorted(directory.glob("*.toml"))
        self.assertEqual(expected, {path.name for path in paths})
        for path in paths:
            with self.subTest(path=path.name):
                self.assertEqual([], adoption.validate_manifest(load(path), str(path)))

    def test_documented_lock_examples_are_accepted(self):
        directory = ROOT / "examples" / "adoption" / "lock"
        expected = {"release.toml", "rolling.toml"}
        paths = sorted(directory.glob("*.toml"))
        self.assertEqual(expected, {path.name for path in paths})
        for path in paths:
            with self.subTest(path=path.name):
                self.assertEqual([], adoption.validate_lock(load(path), str(path)))

    def test_invalid_manifest_fixtures_are_rejected(self):
        paths = sorted((ROOT / "tests" / "fixtures" / "adoption" / "invalid" / "manifest").glob("*.toml"))
        self.assertTrue(paths)
        for path in paths:
            with self.subTest(path=path.name):
                self.assertNotEqual([], adoption.validate_manifest(load(path), str(path)))

    def test_invalid_lock_fixtures_are_rejected(self):
        paths = sorted((ROOT / "tests" / "fixtures" / "adoption" / "invalid" / "lock").glob("*.toml"))
        self.assertTrue(paths)
        for path in paths:
            with self.subTest(path=path.name):
                self.assertNotEqual([], adoption.validate_lock(load(path), str(path)))

    def test_repository_check_reports_success(self):
        stdout = io.StringIO()
        stderr = io.StringIO()
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            result = adoption.main()
        self.assertEqual(0, result)
        self.assertEqual("", stderr.getvalue())
        self.assertIn("Adoption validation passed", stdout.getvalue())


if __name__ == "__main__":
    unittest.main()
