#!/usr/bin/env python3
"""Copy the shared standard into an adopting repository.

Reads `.ailura/standards/adoption.toml`, which declares every shared artifact
and how it is copied:

  managed     the standard owns the file; a difference is overwritten
  reconciled  copied once; a difference is reported and merged by hand

Opt-in artifacts are skipped unless named with `--opt-in`. The default is a
dry run; `--write` applies the copies, and `--apply-reconciled` also overwrites
reconciled files that differ. `--check` reports drift and exits 1 without
writing anything: a missing file, or a `managed` file that differs, is drift;
a differing reconciled file is only reported.

Exit code 0 means no error (with --check: no drift). Exit code 1 means drift or
a manifest error.
"""

import argparse
import difflib
import fnmatch
import shutil
import subprocess
import sys
import tomllib
from dataclasses import dataclass
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
MANIFEST_RELATIVE_PATH = Path(".ailura") / "standards" / "adoption.toml"
MODES = ("managed", "reconciled")
DIFF_LINE_LIMIT = 60


@dataclass(frozen=True)
class Artifact:
    name: str
    path: Path
    destination: Path
    mode: str
    opt_in: bool
    exclude: tuple[str, ...]


@dataclass(frozen=True)
class FileCopy:
    artifact: Artifact
    source: Path
    destination: Path


class ManifestError(Exception):
    pass


def relative_path(value, where) -> Path:
    if not isinstance(value, str) or not value:
        raise ManifestError(f"{where}: must be a non-empty string")
    path = Path(value)
    if path.is_absolute() or ".." in path.parts:
        raise ManifestError(f"{where}: must be relative and stay inside the repository, got {value!r}")
    return path


def load_manifest(source: Path) -> list[Artifact]:
    manifest_path = source / MANIFEST_RELATIVE_PATH
    try:
        with open(manifest_path, "rb") as f:
            data = tomllib.load(f)
    except FileNotFoundError:
        raise ManifestError(f"manifest not found: {manifest_path}")
    except tomllib.TOMLDecodeError as error:
        raise ManifestError(f"{manifest_path}: {error}")

    entries = data.get("artifact")
    if not isinstance(entries, list) or not entries:
        raise ManifestError(f"{manifest_path}: no [[artifact]] entries")

    artifacts = []
    names = set()
    for index, entry in enumerate(entries):
        where = f"{manifest_path}: artifact {index + 1}"
        name = entry.get("name")
        if not isinstance(name, str) or not name:
            raise ManifestError(f"{where}: missing non-empty name")
        if name in names:
            raise ManifestError(f"{where}: duplicate name {name!r}")
        names.add(name)

        path = relative_path(entry.get("path"), f"{where} ({name}) path")
        destination = relative_path(
            entry.get("destination", path.as_posix()),
            f"{where} ({name}) destination",
        )
        mode = entry.get("mode")
        if mode not in MODES:
            raise ManifestError(f"{where} ({name}): mode must be one of {MODES}, got {mode!r}")

        opt_in = entry.get("opt_in", False)
        if not isinstance(opt_in, bool):
            raise ManifestError(f"{where} ({name}): opt_in must be a boolean")

        exclude = entry.get("exclude", [])
        if not isinstance(exclude, list) or not all(
            isinstance(pattern, str) and pattern for pattern in exclude
        ):
            raise ManifestError(f"{where} ({name}): exclude must be a list of non-empty strings")

        artifacts.append(
            Artifact(
                name=name,
                path=path,
                destination=destination,
                mode=mode,
                opt_in=opt_in,
                exclude=tuple(exclude),
            )
        )
    return artifacts


def plan(artifacts: list[Artifact], source: Path) -> list[FileCopy]:
    copies = []
    destinations = {}
    for artifact in artifacts:
        root = source / artifact.path
        if not root.exists():
            raise ManifestError(f"{artifact.name}: {artifact.path} does not exist in {source}")
        if root.is_dir():
            files = [
                path
                for path in sorted(root.rglob("*"))
                if path.is_file()
                and not any(
                    fnmatch.fnmatch(path.relative_to(root).as_posix(), pattern)
                    for pattern in artifact.exclude
                )
            ]
            if not files:
                raise ManifestError(f"{artifact.name}: {artifact.path} has no files after exclusions")
            sources = [(path, artifact.destination / path.relative_to(root)) for path in files]
        else:
            sources = [(root, artifact.destination)]

        for source_file, destination in sources:
            key = destination.as_posix()
            if key in destinations:
                raise ManifestError(
                    f"{artifact.name}: destination {key} is also written by {destinations[key]}"
                )
            destinations[key] = artifact.name
            copies.append(FileCopy(artifact=artifact, source=source_file, destination=destination))
    return copies


def select_artifacts(artifacts: list[Artifact], requested: list[str]) -> list[Artifact]:
    opt_in_names = {artifact.name for artifact in artifacts if artifact.opt_in}
    if not requested:
        return [artifact for artifact in artifacts if not artifact.opt_in]

    selected = set()
    for value in requested:
        for name in value.split(","):
            name = name.strip()
            if not name:
                continue
            if name == "all":
                selected.update(opt_in_names)
            elif name not in opt_in_names:
                raise ManifestError(
                    f"unknown opt-in artifact {name!r}; choose from {sorted(opt_in_names)} or 'all'"
                )
            else:
                selected.add(name)
    return [
        artifact for artifact in artifacts if not artifact.opt_in or artifact.name in selected
    ]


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


def print_diff(copy: FileCopy, destination: Path) -> None:
    try:
        before = destination.read_text().splitlines(keepends=True)
        after = copy.source.read_text().splitlines(keepends=True)
    except UnicodeDecodeError:
        print("    (binary file; no diff)")
        return
    diff = list(
        difflib.unified_diff(
            before,
            after,
            fromfile=f"{destination} (installed)",
            tofile=f"{copy.destination} (standard)",
            n=2,
        )
    )
    for line in diff[:DIFF_LINE_LIMIT]:
        print(f"    {line.rstrip()}")
    if len(diff) > DIFF_LINE_LIMIT:
        print(f"    ... {len(diff) - DIFF_LINE_LIMIT} more diff lines")


def run(copies: list[FileCopy], target: Path, args) -> int:
    counts = {"same": 0, "copy": 0, "update": 0, "reconcile": 0, "conflict": 0}
    drift = 0
    reconciled_drift = 0

    for copy in copies:
        destination = target / copy.destination
        if not destination.resolve().is_relative_to(target):
            print(f"CONFLICT {copy.destination}: resolves outside the target")
            counts["conflict"] += 1
            drift += 1
            continue
        if destination.is_symlink() or destination.is_dir():
            print(f"CONFLICT {copy.destination}: a symlink or directory is in the way")
            counts["conflict"] += 1
            drift += 1
            continue

        if not destination.exists():
            status = "missing"
        elif destination.read_bytes() == copy.source.read_bytes():
            status = "same"
        else:
            status = "differs"

        if status == "same":
            counts["same"] += 1
            if args.verbose:
                print(f"same      {copy.destination}")
            continue

        if status == "missing":
            counts["copy"] += 1
            drift += 1
            if args.write:
                destination.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(copy.source, destination)
                print(f"copied    {copy.destination} ({copy.artifact.mode})")
            else:
                print(f"copy      {copy.destination} ({copy.artifact.mode})")
            continue

        overwrite = copy.artifact.mode == "managed" or args.apply_reconciled
        if overwrite:
            counts["update"] += 1
            drift += 1
            if args.write:
                shutil.copy2(copy.source, destination)
                print(f"updated   {copy.destination} ({copy.artifact.mode})")
            else:
                print(f"update    {copy.destination} ({copy.artifact.mode})")
        else:
            counts["reconcile"] += 1
            reconciled_drift += 1
            print(
                f"reconcile {copy.destination} (differs; merge by hand or use "
                "--apply-reconciled)"
            )
        if args.diff:
            print_diff(copy, destination)

    print()
    if args.write:
        print(
            "Summary: "
            f"{counts['copy']} copied, {counts['update']} updated, "
            f"{counts['reconcile']} left to reconcile, {counts['same']} unchanged"
            + (f", {counts['conflict']} conflicts" if counts["conflict"] else "")
        )
    else:
        print(
            "Summary: "
            f"{counts['copy']} to copy, {counts['update']} to update, "
            f"{counts['reconcile']} to reconcile, {counts['same']} unchanged"
            + (f", {counts['conflict']} conflicts" if counts["conflict"] else "")
        )
    if reconciled_drift and not args.apply_reconciled:
        print(f"{reconciled_drift} reconciled files differ; they are reported, not drift.")
    if not args.write:
        print("Dry run: nothing written. Use --write to apply.")
    if args.check:
        if drift:
            print(f"Check failed: {drift} artifact files are missing or drifted.")
            return 1
        print("Check passed.")
    return 0


def list_artifacts(artifacts: list[Artifact]) -> None:
    for artifact in artifacts:
        marker = "opt-in" if artifact.opt_in else "core  "
        print(
            f"{marker} {artifact.name:<24} {artifact.mode:<11} "
            f"{artifact.path} -> {artifact.destination}"
        )


def parse_args(argv):
    parser = argparse.ArgumentParser(
        description="Copy the shared standard into an adopting repository.",
    )
    parser.add_argument("target", nargs="?", type=Path, help="adopting repository path")
    parser.add_argument(
        "--source",
        type=Path,
        default=REPO_ROOT,
        help="standards checkout to copy from (default: this repository)",
    )
    parser.add_argument("--write", action="store_true", help="apply the copies (default: dry run)")
    parser.add_argument(
        "--check",
        action="store_true",
        help="exit 1 on missing files or a differing managed file; never writes",
    )
    parser.add_argument(
        "--apply-reconciled",
        action="store_true",
        help="with --write, overwrite reconciled files that differ",
    )
    parser.add_argument(
        "--opt-in",
        action="append",
        default=[],
        metavar="NAME",
        help="include an opt-in artifact (repeatable, comma-separated, or 'all')",
    )
    parser.add_argument("--diff", action="store_true", help="show a diff for differing files")
    parser.add_argument("--list", action="store_true", help="list the artifacts and exit")
    parser.add_argument(
        "--check-source",
        action="store_true",
        help="validate the manifest against the source tree and exit",
    )
    parser.add_argument("--verbose", action="store_true", help="also print unchanged files")
    args = parser.parse_args(argv)

    if args.write and args.check:
        parser.error("--write and --check are mutually exclusive")
    if args.apply_reconciled and not args.write:
        parser.error("--apply-reconciled requires --write")
    if not args.check_source and not args.list and args.target is None:
        parser.error("TARGET is required unless --check-source or --list is used")
    return args


def main(argv=None) -> int:
    args = parse_args(argv)
    source = args.source.resolve()
    try:
        artifacts = load_manifest(source)
        if args.check_source:
            copies = plan(artifacts, source)
            print(f"Adoption manifest OK: {len(artifacts)} artifacts, {len(copies)} files.")
            return 0
        if args.list:
            list_artifacts(artifacts)
            return 0

        selected = select_artifacts(artifacts, args.opt_in)
        copies = plan(selected, source)
        target = args.target.resolve()
        if not target.is_dir():
            raise ManifestError(f"target is not a directory: {target}")
        if target == source or target.is_relative_to(source):
            raise ManifestError("target is the standards source or inside it")

        revision = source_revision(source)
        print(f"Source: {source}" + (f" ({revision})" if revision else ""))
        print(f"Target: {target}")
        print()
        return run(copies, target, args)
    except ManifestError as error:
        sys.exit(f"Adoption error: {error}")


if __name__ == "__main__":
    sys.exit(main())
