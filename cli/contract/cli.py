"""Run every contract check and report the failures."""

import sys

from .complexity import validate_complexity
from .issue_templates import validate_issue_templates
from .labels import validate_label_descriptions, validate_label_families
from .loading import (
    ContractError,
    load_contract,
    load_issue_templates,
    load_labels,
    load_pr_templates,
)
from .pr_templates import validate_pr_templates
from .taxonomy import validate_taxonomy


def main() -> int:
    contract = load_contract()
    issue_templates = load_issue_templates()
    pr_templates = load_pr_templates()
    try:
        labels = load_labels()
    except ContractError as error:
        print(error, file=sys.stderr)
        return 1

    errors = []
    errors.extend(validate_issue_templates(contract, issue_templates, labels))
    errors.extend(validate_pr_templates(contract, pr_templates))
    errors.extend(validate_taxonomy(contract, labels))
    if labels is not None:
        errors.extend(validate_label_families(labels))
        errors.extend(validate_label_descriptions(labels))
    errors.extend(validate_complexity(contract, labels))

    if errors:
        print("Contract validation failed:")
        for error in errors:
            print(f"  - {error}")
        return 1
    print("Contract validation passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
