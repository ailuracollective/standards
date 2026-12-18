"""Command-line interface for adopting the standard.

Reads `.ailura/standards/adoption.toml`, which declares every shared artifact
and how it is copied:

  managed     the standard owns the file; a difference is overwritten
  reconciled  copied once; a difference is reported and merged by hand

Opt-in artifacts are skipped unless named with `--opt-in`. The default is a
dry run; `--write` applies the copies, and `--apply-reconciled` also overwrites
reconciled files that differ. `--check` reports drift and exits 1 without
writing anything: a missing file, or a `managed` file that differs, is drift;
a differing reconciled file is only reported. `--diff` prints a unified diff,
standard against installed, for every differing file (truncated per file); it
changes neither what is written nor the exit code.

Exit code 0 means no error (with --check: no drift). Exit code 1 means drift or
a manifest error.
"""

import subprocess
import sys
from pathlib import Path

from cyclopts import App

from ..paths import REPO_ROOT
from .apply import run
from .manifest import Artifact, ManifestError, load_manifest
from .planning import plan, select_artifacts

app = App()


def usage_error(message: str) -> None:
    print(f"Usage error: {message}", file=sys.stderr)
    raise SystemExit(2)


def source_revision(source: Path) -> str | None:
    try:
        result = subprocess.run(
            ["git", "-C", str(source), "rev-parse", "--short", "HEAD"],
            capture_output=True,
            text=True,
            check=True,
        )
    except (OSError, subprocess.CalledProcessError):
        return None
    return result.stdout.strip() or None


def list_artifacts(artifacts: list[Artifact]) -> None:
    for artifact in artifacts:
        marker = "opt-in" if artifact.opt_in else "core  "
        print(f"{marker} {artifact.name:<24} {artifact.mode:<11} " f"{artifact.path} -> {artifact.destination}")


@app.default
def cli(
    target: Path | None = None,
    *,
    source: Path = REPO_ROOT,
    write: bool = False,
    check: bool = False,
    apply_reconciled: bool = False,
    opt_in: list[str] | None = None,
    diff: bool = False,
    list: bool = False,  # pylint: disable=redefined-builtin  # the CLI flag is --list
    check_source: bool = False,
    verbose: bool = False,
) -> None:
    """Copy the shared standard into an adopting repository."""
    if write and check:
        usage_error("--write and --check are mutually exclusive")
    if apply_reconciled and not write:
        usage_error("--apply-reconciled requires --write")
    if not check_source and not list and target is None:
        usage_error("TARGET is required unless --check-source or --list is used")

    source = source.resolve()
    try:
        artifacts = load_manifest(source)
        if check_source:
            copies = plan(artifacts, source)
            print(f"Adoption manifest OK: {len(artifacts)} artifacts, {len(copies)} files.")
            return
        if list:
            list_artifacts(artifacts)
            return

        selected = select_artifacts(artifacts, opt_in or [])
        copies = plan(selected, source)
        target = target.resolve()
        if not target.is_dir():
            raise ManifestError(f"target is not a directory: {target}")
        # Copying into the source would make the standard overwrite itself.
        if target == source or target.is_relative_to(source):
            raise ManifestError("target is the standards source or inside it")

        revision = source_revision(source)
        print(f"Source: {source}" + (f" ({revision})" if revision else ""))
        print(f"Target: {target}")
        print()
        code = run(
            copies,
            target,
            write=write,
            check=check,
            diff=diff,
            apply_reconciled=apply_reconciled,
            verbose=verbose,
        )
        if code:
            raise SystemExit(code)
    except ManifestError as error:
        raise SystemExit(f"Adoption error: {error}") from error


def main() -> None:
    app()


if __name__ == "__main__":
    main()
