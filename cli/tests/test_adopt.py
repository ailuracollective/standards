#!/usr/bin/env python3
"""End-to-end tests for the adoption CLI, run against temporary directories."""

# Pytest injects fixtures as arguments with the same name.
# pylint: disable=redefined-outer-name

import subprocess
import sys
import textwrap

import pytest

from cli.paths import REPO_ROOT


def run_adopt(*args):
    # Run as a module from the repository root so `cli` is importable.
    return subprocess.run(
        [sys.executable, "-m", "cli.adoption.cli", *args],
        check=False,
        capture_output=True,
        text=True,
        cwd=REPO_ROOT,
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


@pytest.fixture
def target(tmp_path):
    path = tmp_path / "target"
    path.mkdir()
    return path


@pytest.fixture
def adopt(target):
    def call(*args):
        return run_adopt(str(target), *args)

    return call


def test_check_source():
    result = run_adopt("--check-source")
    assert result.returncode == 0, result.stderr
    assert "Adoption manifest OK" in result.stdout


def test_list():
    result = run_adopt("--list")
    assert result.returncode == 0, result.stderr
    assert "issue-forms" in result.stdout
    assert "opt-in" in result.stdout


def test_check_reports_missing_without_writing(adopt, target):
    result = adopt("--check")
    assert result.returncode == 1
    assert "Check failed" in result.stdout
    assert not (target / ".github").exists()


def test_write_copies_the_core_set(adopt, target):
    result = adopt("--write")
    assert result.returncode == 0, result.stderr
    assert (target / ".github/ISSUE_TEMPLATE/feat.yml").exists()
    assert (target / ".github/ISSUE_TEMPLATE/config.yml").exists()
    assert (target / ".github/PULL_REQUEST_TEMPLATE/feat.md").exists()
    assert (target / ".github/workflows/policy.yml").exists()
    assert (target / ".github/workflows/labels.yml").exists()
    assert (target / "AGENTS.md").exists()
    # Opt-in artifacts stay out unless selected.
    assert not (target / ".github/workflows/ci.yml").exists()
    assert not (target / ".github/workflows/standard-sync.yml").exists()


def test_opt_in(adopt, target):
    result = adopt("--write", "--opt-in", "standard-sync-workflow")
    assert result.returncode == 0, result.stderr
    assert (target / ".github/workflows/standard-sync.yml").exists()


def test_opt_in_pulls_required_companions(adopt, target):
    result = adopt("--write", "--opt-in", "ci-workflow")
    assert result.returncode == 0, result.stderr
    assert (target / ".github/workflows/ci.yml").exists()
    assert (target / ".github/workflows/prepare.yml").exists()


def test_directory_artifact_copies_supporting_files(tmp_path):
    source = make_source(
        tmp_path / "source",
        """
        [[artifact]]
        name = "skill"
        path = "skills/example"
        mode = "managed"
        """,
        {
            "skills/example/SKILL.md": "---\nname: example\n---\n",
            "skills/example/references/detail.md": "detail\n",
        },
    )
    target = tmp_path / "target"
    target.mkdir()
    result = run_adopt(str(target), "--source", str(source), "--write")
    assert result.returncode == 0, result.stderr
    assert (target / "skills/example/SKILL.md").exists()
    assert (target / "skills/example/references/detail.md").exists()


def test_check_passes_after_write(adopt):
    adopt("--write")
    result = adopt("--check")
    assert result.returncode == 0, result.stdout
    assert "Check passed" in result.stdout


def test_managed_drift_fails_check(adopt, target):
    adopt("--write")
    labels = target / ".github/workflows/labels.yml"
    labels.write_text(labels.read_text() + "\n# local edit\n")
    result = adopt("--check")
    assert result.returncode == 1
    assert "update" in result.stdout


def test_reconciled_drift_is_reported_not_written(adopt, target):
    adopt("--write")
    agents = target / "AGENTS.md"
    agents.write_text(agents.read_text() + "\nlocal fact\n")

    result = adopt("--check")
    assert result.returncode == 0, result.stdout
    assert "reconcile" in result.stdout

    adopt("--write")
    assert "local fact" in agents.read_text()

    adopt("--write", "--apply-reconciled")
    assert "local fact" not in agents.read_text()


def test_reconciled_drift_points_at_diff(adopt, target):
    adopt("--write")
    agents = target / "AGENTS.md"
    agents.write_text(agents.read_text() + "\nlocal fact\n")

    result = adopt("--check")
    assert result.returncode == 0, result.stdout
    assert "rerun with --diff" in result.stdout
    assert "--- AGENTS.md" not in result.stdout


def test_diff_shows_reconciled_difference_without_writing(adopt, target):
    adopt("--write")
    agents = target / "AGENTS.md"
    local = agents.read_text() + "\nlocal fact\n"
    agents.write_text(local)

    result = adopt("--check", "--diff")
    assert result.returncode == 0, result.stdout
    assert "--- AGENTS.md (installed)" in result.stdout
    assert "+++ AGENTS.md (standard)" in result.stdout
    assert "-local fact" in result.stdout
    assert agents.read_text() == local


def test_diff_shows_managed_difference(adopt, target):
    adopt("--write")
    labels = target / ".github/workflows/labels.yml"
    labels.write_text(labels.read_text() + "# local edit\n")

    result = adopt("--check", "--diff")
    assert result.returncode == 1
    assert "--- .github/workflows/labels.yml (installed)" in result.stdout
    assert "-# local edit" in result.stdout


def test_diff_is_empty_when_nothing_differs(adopt):
    adopt("--write")
    result = adopt("--check", "--diff")
    assert result.returncode == 0, result.stdout
    assert "--- " not in result.stdout
    assert "+++ " not in result.stdout


def test_long_diff_is_truncated_with_the_path(adopt, target):
    adopt("--write")
    agents = target / "AGENTS.md"
    agents.write_text("".join(f"local line {number}\n" for number in range(100)))

    result = adopt("--check", "--diff")
    assert "more diff lines; inspect AGENTS.md" in result.stdout


def test_extra_files_are_not_deleted(adopt, target):
    extra = target / ".github/ISSUE_TEMPLATE/local.yml"
    extra.parent.mkdir(parents=True)
    extra.write_text("name: local\n")
    adopt("--write")
    assert extra.exists()


def test_unknown_opt_in(adopt):
    result = adopt("--opt-in", "nope", "--check")
    assert result.returncode == 1
    assert "unknown opt-in" in result.stderr


@pytest.mark.parametrize(
    ("args", "fragment"),
    [
        (("--apply-reconciled",), None),
        (("--write", "--check"), "mutually exclusive"),
    ],
)
def test_invalid_flag_combinations(adopt, args, fragment):
    result = adopt(*args)
    assert result.returncode == 2
    if fragment:
        assert fragment in result.stderr


def test_complete_adoption_is_reproducible(adopt, target):
    first = adopt("--write")
    assert first.returncode == 0, first.stderr
    assert "copied" in first.stdout

    check = adopt("--check")
    assert check.returncode == 0, check.stdout
    assert "Check passed" in check.stdout

    before = snapshot(target)
    second = adopt("--write")
    assert second.returncode == 0, second.stderr
    assert "0 copied, 0 updated, 0 left to reconcile" in second.stdout
    assert snapshot(target) == before


def test_managed_drift_is_overwritten_and_check_is_read_only(adopt, target):
    adopt("--write")
    labels = target / ".github" / "workflows" / "labels.yml"
    source = labels.read_bytes()
    labels.write_bytes(source + b"# local edit\n")

    check = adopt("--check")
    assert check.returncode == 1
    assert ".github/workflows/labels.yml" in check.stdout
    assert labels.read_bytes() == source + b"# local edit\n"

    write = adopt("--write")
    assert write.returncode == 0, write.stderr
    assert labels.read_bytes() == source
    assert adopt("--check").returncode == 0


def test_target_must_be_a_directory(target):
    missing = target / "missing"
    result = run_adopt(str(missing), "--check")
    assert result.returncode == 1
    assert "target is not a directory" in result.stderr
    assert not missing.exists()

    file_target = target / "file"
    file_target.write_text("not a directory\n")
    result = run_adopt(str(file_target), "--check")
    assert result.returncode == 1
    assert "target is not a directory" in result.stderr
    assert file_target.read_text() == "not a directory\n"


def test_target_inside_source_is_rejected(target):
    source = make_source(
        target / "source",
        """
        [[artifact]]
        name = "shared"
        path = "shared.txt"
        mode = "managed"
        """,
        {"shared.txt": "shared\n"},
    )
    for destination in (source, source / "nested"):
        if destination != source:
            destination.mkdir()
        result = run_adopt(str(destination), "--source", str(source), "--check")
        assert result.returncode == 1
        assert "target is the standards source or inside it" in result.stderr


@pytest.mark.parametrize(
    ("manifest", "fragment"),
    [
        (
            """
            [[artifact]]
            name = "missing"
            path = "missing.txt"
            mode = "managed"
            """,
            "does not exist",
        ),
        (
            """
            [[artifact]]
            name = "escape"
            path = "../outside.txt"
            mode = "managed"
            """,
            "must be relative and stay inside the repository",
        ),
    ],
)
def test_manifest_failure_leaves_target_untouched(tmp_path, manifest, fragment):
    source = make_source(tmp_path / "source", manifest)
    target = tmp_path / "target"
    target.mkdir()
    result = run_adopt(str(target), "--source", str(source), "--write")
    assert result.returncode == 1
    assert fragment in result.stderr
    assert list(target.iterdir()) == []


def test_conflicting_destination_is_reported_and_left_alone(adopt, target):
    conflict = target / ".github" / "workflows" / "policy.yml"
    conflict.mkdir(parents=True)
    result = adopt("--write")
    assert "CONFLICT .github/workflows/policy.yml" in result.stdout
    assert conflict.is_dir()
    assert (target / ".github/workflows/labels.yml").is_file()

    check = adopt("--check")
    assert check.returncode == 1
    assert "CONFLICT .github/workflows/policy.yml" in check.stdout


def test_symlinked_destination_cannot_escape_target(adopt, target, tmp_path):
    outside = tmp_path / "outside"
    outside.mkdir()
    destination = target / ".github" / "ISSUE_TEMPLATE"
    destination.parent.mkdir(parents=True)
    try:
        destination.symlink_to(outside, target_is_directory=True)
    except OSError:
        pytest.skip("symlinks are not available")
    result = adopt("--check")
    assert result.returncode == 1
    assert "resolves outside the target" in result.stdout
    assert list(outside.iterdir()) == []
