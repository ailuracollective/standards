"""Read workflow files and navigate their YAML."""

from pathlib import Path

import yaml

WORKFLOW_PATTERNS = (
    ".github/workflows/*.yml",
    "templates/.github/workflows/*.yml",
)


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
