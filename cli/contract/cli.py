"""Run every contract check and report the failures."""

import sys

from ..paths import REPO_ROOT
from .complexity import validate_complexity
from .guidance import validate_agent_guidance
from .inventory import validate_contract_inventory
from .issue_templates import validate_issue_templates
from .labels import validate_label_descriptions, validate_label_families
from .loading import (
    ContractError,
    load_contract,
    load_issue_templates,
    load_labels,
    load_policy,
    load_pr_templates,
)
from .policy_inputs import validate_policy_inputs
from .pr_templates import validate_pr_templates
from .skills import validate_skills
from .taxonomy import validate_taxonomy


def main() -> int:
    contract = load_contract()
    issue_templates = load_issue_templates()
    pr_templates = load_pr_templates()
    try:
        labels = load_labels()
        policy = load_policy()
    except ContractError as error:
        print(error, file=sys.stderr)
        return 1

    errors = []
    errors.extend(validate_contract_inventory(contract))
    errors.extend(validate_issue_templates(contract, issue_templates, labels))
    errors.extend(validate_pr_templates(contract, pr_templates))
    errors.extend(validate_taxonomy(contract, labels))
    if labels is not None:
        errors.extend(validate_label_families(labels))
        errors.extend(validate_label_descriptions(labels))
    errors.extend(validate_complexity(contract, labels))
    errors.extend(validate_policy_inputs(contract, labels, policy, REPO_ROOT))
    errors.extend(validate_agent_guidance(REPO_ROOT))
    errors.extend(validate_skills(REPO_ROOT))

    if errors:
        print("Contract validation failed:")
        for error in errors:
            print(f"  - {error}")
        return 1
    print("Contract validation passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
