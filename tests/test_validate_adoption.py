import contextlib
import importlib.util
import io
import shutil
import tempfile
import tomllib
import unittest
from pathlib import Path
from unittest import mock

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

    def test_wrong_toml_types_return_diagnostics(self):
        cases = [
            ("source.channel", ("source", "channel")),
            ("project.type", ("project", "type")),
            ("root.language", ("project", "roots", 0, "language")),
            ("root.structure", ("project", "roots", 0, "structure")),
            ("release.mode", ("release", "mode")),
        ]
        example = ROOT / "examples" / "adoption" / "manifest" / "rust-single.toml"
        for name, keys in cases:
            document = load(example)
            target = document
            for key in keys[:-1]:
                target = target[key]
            target[keys[-1]] = ["wrong-type"]
            with self.subTest(field=name):
                self.assertNotEqual([], adoption.validate_manifest(document, name))

    def test_repository_check_rejects_changed_documented_example(self):
        with tempfile.TemporaryDirectory() as directory:
            manifests = Path(directory) / "manifest"
            shutil.copytree(ROOT / "examples" / "adoption" / "manifest", manifests)
            example = manifests / "rust-single.toml"
            example.write_text(
                example.read_text().replace("schema-version = 1", "schema-version = 2", 1)
            )
            stdout = io.StringIO()
            stderr = io.StringIO()
            with (
                mock.patch.object(adoption, "MANIFEST_EXAMPLES", manifests),
                contextlib.redirect_stdout(stdout),
                contextlib.redirect_stderr(stderr),
            ):
                result = adoption.main()
        self.assertEqual(1, result)
        self.assertEqual("", stdout.getvalue())
        self.assertIn("Adoption validation failed:", stderr.getvalue())
        self.assertIn("must be the integer 1", stderr.getvalue())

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
