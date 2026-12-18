"""Apply planned copies and report their outcome."""

import difflib
import shutil
from pathlib import Path

from .planning import FileCopy

DIFF_LINE_LIMIT = 60


def print_diff(copy: FileCopy, destination: Path) -> None:
    """Print a unified diff of the standard against the installed file.

    Both headers use the target-relative path, so the report is copy-pasteable
    and a truncated diff still names the file to inspect.
    """
    try:
        installed = destination.read_text().splitlines(keepends=True)
        standard = copy.source.read_text().splitlines(keepends=True)
    except UnicodeDecodeError:
        print("    (binary file; no diff)")
        return
    diff = list(
        difflib.unified_diff(
            installed,
            standard,
            fromfile=f"{copy.destination} (installed)",
            tofile=f"{copy.destination} (standard)",
            n=2,
        )
    )
    for line in diff[:DIFF_LINE_LIMIT]:
        print(f"    {line.rstrip()}")
    if len(diff) > DIFF_LINE_LIMIT:
        print(f"    ... {len(diff) - DIFF_LINE_LIMIT} more diff lines; inspect {copy.destination}")


def run(
    copies: list[FileCopy],
    target: Path,
    *,
    write: bool,
    check: bool,
    diff: bool,
    apply_reconciled: bool,
    verbose: bool,
) -> int:
    counts = {"same": 0, "copy": 0, "update": 0, "reconcile": 0, "conflict": 0}
    drift = 0
    reconciled_drift = 0

    for copy in copies:
        destination = target / copy.destination
        # Refuse anything that would write outside the target or through a
        # symlink: the adopting repository must stay the only thing touched.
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
            if verbose:
                print(f"same      {copy.destination}")
            continue

        if status == "missing":
            counts["copy"] += 1
            drift += 1
            if write:
                destination.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(copy.source, destination)
                print(f"copied    {copy.destination} ({copy.artifact.mode})")
            else:
                print(f"copy      {copy.destination} ({copy.artifact.mode})")
            continue

        overwrite = copy.artifact.mode == "managed" or apply_reconciled
        if overwrite:
            counts["update"] += 1
            drift += 1
            if write:
                shutil.copy2(copy.source, destination)
                print(f"updated   {copy.destination} ({copy.artifact.mode})")
            else:
                print(f"update    {copy.destination} ({copy.artifact.mode})")
        else:
            counts["reconcile"] += 1
            reconciled_drift += 1
            hint = "" if diff else "rerun with --diff to inspect, "
            print(f"reconcile {copy.destination} (differs; {hint}merge by hand or use --apply-reconciled)")
        if diff:
            print_diff(copy, destination)

    print()
    if write:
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
    if reconciled_drift and not apply_reconciled:
        hint = "" if diff else "; rerun with --diff to see what differs"
        print(f"{reconciled_drift} reconciled files differ; they are reported, not drift{hint}.")
    if not write:
        print("Dry run: nothing written. Use --write to apply.")
    if check:
        if drift:
            print(f"Check failed: {drift} artifact files are missing or drifted.")
            return 1
        print("Check passed.")
    return 0
