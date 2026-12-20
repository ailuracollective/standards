"""The repository invariants actionlint and the schema cannot see."""

from pathlib import Path

from .loading import jobs, load_workflow, steps, triggers, workflow_files

CHECKOUT_PREFIX = "actions/checkout@"
MOVING_BRANCHES = {"main", "master"}
ACTION_FILES = ("action.yml", "action.yaml")
HEAD_REF = "github.event.pull_request.head.ref"
HEAD_REPO = "github.event.pull_request.head.repo.full_name"


def check_action_ref(shown: Path, where: str, uses: str):
    # actionlint owns the reference syntax; only a moving branch is ours.
    if "@" not in uses:
        return []
    ref = uses.rsplit("@", 1)[1]
    if ref in MOVING_BRANCHES:
        return [f"{shown}: {where}: pin '{uses}' to a tag or SHA, " f"not the moving '{ref}' branch"]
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
    # A local `uses:` of a YAML file is a reusable workflow, not an action.
    if target.is_file() and target.suffix in {".yml", ".yaml"}:
        return check_local_workflow(root, shown, where, uses)
    return [f"{shown}: {where}: local reference '{uses}' does not exist"]


def check_head_ref_exemption(shown: Path, where: str, condition):
    # A branch name proves nothing about who pushed it: a fork can reuse it.
    if not isinstance(condition, str):
        return []
    if HEAD_REF not in condition or HEAD_REPO in condition:
        return []
    return [f"{shown}: {where}: a pull request exemption by head ref must also " f"require {HEAD_REPO}"]


def check_workflow(root: Path, path: Path) -> list:
    workflow = load_workflow(path)
    shown = path.relative_to(root)
    errors = []

    if "permissions" not in workflow:
        errors.append(f"{shown}: missing top-level permissions")

    for job_id, job in jobs(workflow):
        job_where = f"job '{job_id}'"
        errors.extend(check_head_ref_exemption(shown, job_where, job.get("if")))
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
                errors.append(f"{shown}: {job_where}: missing or invalid timeout-minutes")

        for number, step in steps(job):
            step_where = f"{job_where} step {number}"
            uses = step.get("uses")
            if not isinstance(uses, str):
                continue
            if uses.startswith(CHECKOUT_PREFIX):
                options = step.get("with") or {}
                if options.get("persist-credentials") not in (False, "false"):
                    errors.append(f"{shown}: {step_where}: {uses} must set " "persist-credentials: false")
            if uses.startswith("./"):
                errors.extend(check_local_step(root, shown, step_where, uses))
            elif not uses.startswith("docker://"):
                errors.extend(check_action_ref(shown, step_where, uses))

    return errors


def validate(root: Path) -> list:
    errors = []
    for path in workflow_files(root):
        errors.extend(check_workflow(root, path))
    return errors
