"""Check the title/label/branch mappings in the taxonomy section."""

from .labels import CANONICAL_TYPE_LABELS


def validate_taxonomy(contract, labels):
    errors = []
    taxonomy = contract.get("taxonomy", {})
    issue_contract = contract.get("issue", {})
    pr_contract = contract.get("pr", {})

    pr_title_to_label = taxonomy.get("pr_title_to_label", {})
    for pr_type, label in pr_title_to_label.items():
        if not isinstance(label, str):
            errors.append(f"Taxonomy: label for PR type '{pr_type}' must be a string or \"\", got {label!r}")
            continue
        if label and label not in CANONICAL_TYPE_LABELS:
            errors.append(f"Taxonomy: label '{label}' for PR type '{pr_type}' is not in the canonical type:* set")
        elif labels is not None and label and label not in labels:
            errors.append(f"Taxonomy: label '{label}' for PR type '{pr_type}' not found in labels.yml")

    pr_types_in_contract = set(pr_contract.get("types", []))
    pr_types_in_mapping = set(pr_title_to_label.keys())
    missing_pr_types = pr_types_in_contract - pr_types_in_mapping
    if missing_pr_types:
        errors.append(f"Taxonomy: pr_title_to_label missing PR types: {sorted(missing_pr_types)}")

    issue_to_pr_title = taxonomy.get("issue_to_pr_title", {})
    issue_types_in_contract = set(issue_contract.get("types", {}).keys())
    issue_types_in_mapping = set(issue_to_pr_title.keys())
    missing_issue_types = issue_types_in_contract - issue_types_in_mapping
    if missing_issue_types:
        errors.append(f"Taxonomy: issue_to_pr_title missing issue types: {sorted(missing_issue_types)}")

    for issue_type in issue_to_pr_title:
        if issue_type not in issue_types_in_contract:
            errors.append(f"Taxonomy: issue_to_pr_title has unknown issue type '{issue_type}'")

    for issue_type, pr_type in issue_to_pr_title.items():
        if not isinstance(pr_type, str):
            errors.append(f"Taxonomy: issue_to_pr_title['{issue_type}'] must be a string or \"\", got {pr_type!r}")
            continue
        if pr_type and pr_type not in pr_types_in_contract:
            errors.append(f"Taxonomy: issue_to_pr_title['{issue_type}'] = '{pr_type}' " f"is not a valid PR type")

    pr_title_to_branch = taxonomy.get("pr_title_to_branch", {})
    missing_branch_types = pr_types_in_contract - set(pr_title_to_branch.keys())
    if missing_branch_types:
        errors.append(f"Taxonomy: pr_title_to_branch missing PR types: {sorted(missing_branch_types)}")
    for pr_type, branch in pr_title_to_branch.items():
        if pr_type not in pr_types_in_contract:
            errors.append(f"Taxonomy: pr_title_to_branch has unknown PR type '{pr_type}'")
        if branch and (branch != branch.lower() or " " in branch):
            errors.append(f"Taxonomy: invalid branch type '{branch}' for PR type '{pr_type}'")

    return errors
