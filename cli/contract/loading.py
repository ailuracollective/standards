"""Read the contract, templates and labels from the repository."""

import tomllib
from pathlib import Path

import yaml

from ..paths import REPO_ROOT
from .pr_templates import PR_TEMPLATE_DIR


class ContractError(Exception):
    pass


def load_yaml(path: Path):
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)


def load_contract():
    with open(REPO_ROOT / ".ailura" / "standards" / "contract.toml", "rb") as f:
        return tomllib.load(f)


def load_policy():
    path = REPO_ROOT / ".github" / "workflows" / "policy.yml"
    if not path.exists():
        raise ContractError("Missing .github/workflows/policy.yml")
    policy = load_yaml(path)
    triage_path = REPO_ROOT / ".github" / "workflows" / "triage.yml"
    if triage_path.exists():
        # The contribution gate is split by trigger; check both input sets together.
        jobs = (load_yaml(triage_path) or {}).get("jobs") or {}
        policy_jobs = policy.setdefault("jobs", {})
        overlap = sorted(set(policy_jobs) & set(jobs))
        if overlap:
            raise ContractError(f"Duplicate jobs in policy.yml and triage.yml: {overlap}")
        policy_jobs.update(jobs)
    return policy


def load_issue_templates():
    templates = {}
    template_dir = REPO_ROOT / ".github" / "ISSUE_TEMPLATE"
    for path in template_dir.glob("*.yml"):
        if path.name == "config.yml":
            continue
        template = load_yaml(path)
        templates[path.stem] = template
    return templates


def load_pr_templates():
    templates = {}
    template_dir = REPO_ROOT / PR_TEMPLATE_DIR
    for path in template_dir.glob("*.md"):
        template = path.read_text()
        templates[path.stem] = template
    return templates


def load_labels():
    path = REPO_ROOT / ".ailura" / "standards" / "labels.yml"
    if not path.exists():
        return None
    labels = load_yaml(path)
    names = [label["name"] for label in labels]
    # A duplicate name would silently shadow an entry downstream.
    duplicates = sorted({name for name in names if names.count(name) > 1})
    if duplicates:
        raise ContractError(f"Duplicate labels in labels.yml: {duplicates}")
    return {label["name"]: label.get("description", "") for label in labels}
