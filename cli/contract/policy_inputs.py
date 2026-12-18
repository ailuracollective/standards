"""Check that the gate inputs in policy.yml agree with the contract."""

from pathlib import Path

from .pr_templates import DEFAULT_PR_TEMPLATE, PR_TEMPLATE_DIR


def _action_inputs(policy, job_id, action):
    """The `with:` mapping of the step calling `action` in `job_id`, or None."""
    job = (policy.get("jobs") or {}).get(job_id) or {}
    for step in job.get("steps") or []:
        if not isinstance(step, dict):
            continue
        uses = step.get("uses") or ""
        if uses.startswith(f"ailuracollective/actions/{action}@"):
            return step.get("with") or {}
    return None


def _csv(value):
    if not isinstance(value, str):
        return []
    return [item.strip() for item in value.split(",") if item.strip()]


def validate_policy_inputs(contract, labels, policy, root: Path):
    errors = []
    pr_inputs = _action_inputs(policy, "pull-request-policy", "pull-request")
    triage_inputs = _action_inputs(policy, "triage", "triage")
    if pr_inputs is None:
        errors.append("Policy: no ailuracollective/actions/pull-request step in job 'pull-request-policy'")
    if triage_inputs is None:
        errors.append("Policy: no ailuracollective/actions/triage step in job 'triage'")

    if pr_inputs is not None:
        expected_types = sorted(contract["pr"]["types"])
        title_types = sorted(set(_csv(pr_inputs.get("title-types"))))
        if title_types != expected_types:
            errors.append(f"Policy: title-types {title_types} != contract PR types {expected_types}")

        expected_labels = sorted({entry["label"] for entry in contract["issue"]["types"].values()})
        type_labels = sorted(set(_csv(pr_inputs.get("type-labels"))))
        if type_labels != expected_labels:
            errors.append(f"Policy: type-labels {type_labels} != contract issue type labels {expected_labels}")

        required_for = contract["issue"]["complexity"]["required_for"]
        approved_label = pr_inputs.get("approved-label")
        if approved_label not in required_for:
            errors.append(
                f"Policy: approved-label {approved_label!r} is not in contract complexity required_for {required_for}"
            )

        template_dir = pr_inputs.get("template-dir")
        if not template_dir:
            errors.append("Policy: pull-request step has no template-dir")
        elif not (root / template_dir).is_dir():
            errors.append(f"Policy: template-dir {template_dir!r} does not exist")
        elif Path(template_dir) != Path(PR_TEMPLATE_DIR):
            errors.append(f"Policy: template-dir {template_dir!r} != loaded directory {PR_TEMPLATE_DIR!r}")
        default_template = pr_inputs.get("default-template")
        if not default_template:
            errors.append("Policy: pull-request step has no default-template")
        elif not (root / default_template).is_file():
            errors.append(f"Policy: default-template {default_template!r} does not exist")
        elif Path(default_template) != Path(DEFAULT_PR_TEMPLATE):
            errors.append(f"Policy: default-template {default_template!r} != default form {DEFAULT_PR_TEMPLATE!r}")

        if pr_inputs.get("enable-body-structure") is False:
            errors.append("Policy: enable-body-structure is false but the contract requires PR body headings")

    if triage_inputs is not None and labels is not None:
        auto_label = triage_inputs.get("auto-label-name")
        if auto_label and auto_label not in labels:
            errors.append(f"Policy: auto-label-name {auto_label!r} not found in labels.yml")

    return errors
