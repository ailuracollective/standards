#!/usr/bin/env python3
"""Validate GitHub workflow semantics that the schema and actionlint cannot.

`check-jsonschema` validates the workflow schema and `actionlint` checks
expressions, the job graph, runner labels and shell snippets. Neither checks the
repository invariants here, because they are local policy rather than GitHub
syntax:

1. Every job that runs steps sets `timeout-minutes`.
2. Every `actions/checkout` step sets `persist-credentials: false`.
3. Every workflow declares top-level `permissions`.
4. Remote action references are not pinned to the moving `main` or `master`.
5. Every local reference exists, and a local reusable workflow declares
   `workflow_call`.

Exit code 0 means all validations passed. Exit code 1 means at least one failed.
"""

import sys
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
WORKFLOW_PATTERNS = (
    ".github/workflows/*.yml",
    "templates/.github/workflows/*.yml",
)
CHECKOUT_PREFIX = "actions/checkout@"
MOVING_BRANCHES = {"main", "master"}
ACTION_FILES = ("action.yml", "action.yaml")


def workflow_files(root: Path):
    """Every workflow file the standard owns, sorted within each directory."""
    files = []
    for pattern in WORKFLOW_PATTERNS:
        files.extend(sorted(root.glob(pattern)))
    return files


def load_workflow(path: Path) -> dict:
    with path.open(encoding="utf-8") as handle:
        data = yaml.safe_load(handle)
    return data if isinstance(data, dict) else {}


def triggers(workflow: dict):
    # YAML 1.1 parses an unquoted `on` as the boolean True.
    return workflow.get("on", workflow.get(True)) or {}


def jobs(workflow: dict):
    for job_id, job in (workflow.get("jobs") or {}).items():
        if isinstance(job, dict):
            yield job_id, job


def steps(job: dict):
    for number, step in enumerate(job.get("steps") or [], start=1):
        if isinstance(step, dict):
            yield number, step


def check_action_ref(shown: Path, where: str, uses: str):
    # actionlint owns the reference syntax; only a moving branch is ours.
    if "@" not in uses:
        return []
    ref = uses.rsplit("@", 1)[1]
    if ref in MOVING_BRANCHES:
        return [
            f"{shown}: {where}: pin '{uses}' to a tag or SHA, "
            f"not the moving '{ref}' branch"
        ]
    return []


def resolve_local(root: Path, uses: str):
    target = (root / uses).resolve()
    if not target.is_relative_to(root.resolve()):
        return None
    return target


def check_local_workflow(root: Path, shown: Path, where: str, uses: str):
    target = resolve_local(root, uses)
    if target is None or not target.is_file():
        return [f"{shown}: {where}: reusable workflow '{uses}' does not exist"]
    if "workflow_call" not in triggers(load_workflow(target)):
        return [f"{shown}: {where}: '{uses}' does not declare workflow_call"]
    return []


def check_local_step(root: Path, shown: Path, where: str, uses: str):
    target = resolve_local(root, uses)
    if target is None:
        return [f"{shown}: {where}: local reference '{uses}' escapes the repository"]
    if target.is_dir():
        if not any((target / name).is_file() for name in ACTION_FILES):
            return [f"{shown}: {where}: local action '{uses}' has no action.yml"]
        return []
    if target.is_file() and target.suffix in {".yml", ".yaml"}:
        return check_local_workflow(root, shown, where, uses)
    return [f"{shown}: {where}: local reference '{uses}' does not exist"]


def check_workflow(root: Path, path: Path) -> list:
    workflow = load_workflow(path)
    shown = path.relative_to(root)
    errors = []

    if "permissions" not in workflow:
        errors.append(f"{shown}: missing top-level permissions")

    for job_id, job in jobs(workflow):
        job_where = f"job '{job_id}'"
        uses = job.get("uses")
        if isinstance(uses, str):
            # A job-level `uses` is always a reusable workflow, never an action.
            if uses.startswith("./"):
                errors.extend(check_local_workflow(root, shown, job_where, uses))
            else:
                errors.extend(check_action_ref(shown, job_where, uses))
        else:
            timeout = job.get("timeout-minutes")
            if isinstance(timeout, bool) or not isinstance(timeout, int) or timeout <= 0:
                errors.append(
                    f"{shown}: {job_where}: missing or invalid timeout-minutes"
                )

        for number, step in steps(job):
            step_where = f"{job_where} step {number}"
            uses = step.get("uses")
            if not isinstance(uses, str):
                continue
            if uses.startswith(CHECKOUT_PREFIX):
                options = step.get("with") or {}
                if options.get("persist-credentials") not in (False, "false"):
                    errors.append(
                        f"{shown}: {step_where}: {uses} must set "
                        "persist-credentials: false"
                    )
            if uses.startswith("./"):
                errors.extend(check_local_step(root, shown, step_where, uses))
            elif not uses.startswith("docker://"):
                errors.extend(check_action_ref(shown, step_where, uses))

    return errors


def validate(root: Path = REPO_ROOT) -> list:
    errors = []
    for path in workflow_files(root):
        errors.extend(check_workflow(root, path))
    return errors


def main() -> int:
    errors = validate(REPO_ROOT)
    if errors:
        for error in errors:
            print(error)
        print(f"\nWorkflow validation failed: {len(errors)} error(s).", file=sys.stderr)
        return 1
    print(f"Workflow validation passed: {len(workflow_files(REPO_ROOT))} workflows.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
