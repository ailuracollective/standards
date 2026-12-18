#!/usr/bin/env python3
"""Validate that issue and PR templates match the canonical contract.

This script checks:
1. Issue templates have the correct sections (matching contract.toml)
2. PR templates have the correct headings (matching contract.toml)
3. Labels named in templates exist in labels.yml when present
4. Taxonomy mappings are consistent
5. Complexity label policy and standard label entries match contract.toml when present
6. Every standard label description carries the `[Ailura] ` provenance prefix when present
7. Label families keep the canonical order, the frozen `type:*` and `priority:*`
   sets, and the `family:name` separator when present
8. Pull request template coverage: no template without a contract type, the default
   form aside, and the default form carries the required common headings

Exit code 0 means all validations passed. Exit code 1 means at least one validation failed.
"""

import sys
import tomllib
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).parent.parent

# Provenance marker: it tells a standard label apart from a repository's own.
LABEL_DESCRIPTION_PREFIX = "[Ailura] "

# The label contract. Prose states the family rules; these sets are where a change
# to the standard label set is caught, so a count in the docs cannot rot silently.
CANONICAL_FAMILIES = [
    "type",
    "status",
    "complexity",
    "priority",
    "release",
]
CANONICAL_TYPE_LABELS = [
    "type:bug",
    "type:feature",
    "type:improvement",
    "type:task",
    "type:documentation",
]
CANONICAL_PRIORITY_LABELS = [
    "priority:critical",
    "priority:high",
    "priority:medium",
    "priority:low",
]

# The default form is not a title type; it is resolved by the gate fallback.
DEFAULT_PR_TEMPLATE_STEM = "PULL_REQUEST_TEMPLATE"


def load_yaml(path: Path):
    with open(path) as f:
        return yaml.safe_load(f)


def load_contract():
    with open(REPO_ROOT / ".ailura" / "standards" / "contract.toml", "rb") as f:
        return tomllib.load(f)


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
    template_dir = REPO_ROOT / ".github" / "PULL_REQUEST_TEMPLATE"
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
    duplicates = sorted({name for name in names if names.count(name) > 1})
    if duplicates:
        sys.exit(f"Duplicate labels in labels.yml: {duplicates}")
    return {label["name"]: label.get("description", "") for label in labels}


def validate_issue_templates(contract, templates, labels):
    errors = []
    issue_contract = contract["issue"]
    common_ids = [s["id"] for s in issue_contract["common"]]
    matched_stems = set()

    for type_name, type_contract in issue_contract["types"].items():
        # Find all templates matching this type's title prefix
        matching = [
            (stem, t) for stem, t in templates.items()
            if t.get("title") == type_contract["title_prefix"]
        ]

        if len(matching) == 0:
            errors.append(
                f"Issue type '{type_name}': no template found with title "
                f"'{type_contract['title_prefix']}'"
            )
            continue

        if len(matching) > 1:
            stems = [stem for stem, _ in matching]
            errors.append(
                f"Issue type '{type_name}': multiple templates match title "
                f"'{type_contract['title_prefix']}': {stems}"
            )
            continue

        matched_stems.add(matching[0][0])
        template = matching[0][1]

        # Check labels
        template_labels = set(template.get("labels", []))
        expected_labels = {type_contract["label"], "status:needs-review"}
        if template_labels != expected_labels:
            errors.append(
                f"Issue type '{type_name}': labels {sorted(template_labels)} != expected {sorted(expected_labels)}"
            )

        # Check that all labels exist in labels.yml when present.
        if labels is not None:
            for label in template_labels:
                if label not in labels:
                    errors.append(
                        f"Issue type '{type_name}': label '{label}' not found in labels.yml"
                    )

        # Collect input fields. `markdown` elements have no id; every other
        # element must carry one, or the template is malformed.
        extra_ids = [s["id"] for s in type_contract.get("extra", [])]
        expected_sections = common_ids + extra_ids
        input_fields = []
        actual_sections = []
        for index, field in enumerate(template.get("body", [])):
            if field.get("type") == "markdown":
                continue
            field_id = field.get("id")
            if not field_id:
                errors.append(
                    f"Issue type '{type_name}': body element {index} of type "
                    f"'{field.get('type')}' is missing a required id"
                )
                continue
            input_fields.append((field, field_id))
            actual_sections.append(field_id)

        # Check that all expected sections are present
        missing = set(expected_sections) - set(actual_sections)
        if missing:
            errors.append(
                f"Issue type '{type_name}': missing sections {sorted(missing)}"
            )

        # Check that there are no extra sections
        unexpected = set(actual_sections) - set(expected_sections)
        if unexpected:
            errors.append(
                f"Issue type '{type_name}': unexpected sections {sorted(unexpected)}"
            )

        # Check that the full sequence matches the contract exactly: the common
        # sections first, then the type-specific sections.
        if actual_sections != expected_sections:
            errors.append(
                f"Issue type '{type_name}': sections {actual_sections} != expected {expected_sections}"
            )

        # Check required/optional validation
        for field, field_id in input_fields:
            is_required = field.get("validations", {}).get("required", False)

            # Find the section in the contract
            section_contract = None
            for section in issue_contract["common"]:
                if section["id"] == field_id:
                    section_contract = section
                    break
            if section_contract is None:
                for section in type_contract.get("extra", []):
                    if section["id"] == field_id:
                        section_contract = section
                        break

            if section_contract:
                expected_required = section_contract["required"]
                if is_required != expected_required:
                    errors.append(
                        f"Issue type '{type_name}' field '{field_id}': required={is_required} != expected {expected_required}"
                    )

    # Check for templates that don't match any contract type
    unmatched = set(templates.keys()) - matched_stems
    if unmatched:
        errors.append(
            f"Unmatched issue templates (no contract type): {sorted(unmatched)}"
        )

    return errors


def validate_pr_templates(contract, templates):
    errors = []
    pr_contract = contract["pr"]
    common_sections = pr_contract["common"]
    common_labels = [s["label"] for s in common_sections]
    required_labels = [s["label"] for s in common_sections if s["required"]]

    for type_name in pr_contract["types"]:
        template = templates.get(type_name)
        if template is None:
            errors.append(f"PR type '{type_name}': no template found")
            continue

        # Check headings
        extra_sections = pr_contract.get("extra", {}).get(type_name, [])
        extra_labels = [s["label"] for s in extra_sections]

        actual_headings = [
            line[3:].strip() for line in template.split("\n") if line.startswith("## ")
        ]

        # Check that all required headings are present
        missing = set(required_labels) - set(actual_headings)
        if missing:
            errors.append(
                f"PR type '{type_name}': missing required headings {sorted(missing)}"
            )

        # Check that all headings are in the contract
        all_expected = set(common_labels + extra_labels)
        extra = set(actual_headings) - all_expected
        if extra:
            errors.append(
                f"PR type '{type_name}': unexpected headings {sorted(extra)}"
            )

        # Check that required common headings appear in the correct relative order
        required_in_template = [h for h in actual_headings if h in required_labels]
        if required_in_template != required_labels:
            errors.append(
                f"PR type '{type_name}': required headings {required_in_template} != expected {required_labels}"
            )

        # Check that type-specific headings appear in the correct relative order
        extra_in_template = [h for h in actual_headings if h in extra_labels]
        if extra_in_template != extra_labels:
            errors.append(
                f"PR type '{type_name}': type-specific headings {extra_in_template} != expected {extra_labels}"
            )

    # A template without a contract type is never resolved by the gate, so it would
    # sit in the directory looking authoritative while checking nothing.
    orphans = set(templates) - set(pr_contract["types"]) - {DEFAULT_PR_TEMPLATE_STEM}
    if orphans:
        errors.append(
            f"Unmatched pull request templates (no contract type): {sorted(orphans)}"
        )

    unknown_extra = set(pr_contract.get("extra", {})) - set(pr_contract["types"])
    if unknown_extra:
        errors.append(
            f"PR extra sections for unknown types: {sorted(unknown_extra)}"
        )

    # The default form is the fallback body, so it carries the required common
    # headings and nothing outside the common contract.
    default_template = templates.get(DEFAULT_PR_TEMPLATE_STEM)
    if default_template is None:
        errors.append("PR default: no PULL_REQUEST_TEMPLATE.md found")
    else:
        default_headings = [
            line[3:].strip()
            for line in default_template.split("\n")
            if line.startswith("## ")
        ]
        missing = set(required_labels) - set(default_headings)
        if missing:
            errors.append(f"PR default: missing required headings {sorted(missing)}")
        unexpected = set(default_headings) - set(common_labels)
        if unexpected:
            errors.append(
                f"PR default: headings outside the common contract {sorted(unexpected)}"
            )

    return errors


def validate_taxonomy(contract, labels):
    errors = []
    taxonomy = contract.get("taxonomy", {})
    issue_contract = contract.get("issue", {})
    pr_contract = contract.get("pr", {})

    # Check that all labels in taxonomy mappings exist in labels.yml when present.
    pr_title_to_label = taxonomy.get("pr_title_to_label", {})
    for pr_type, label in pr_title_to_label.items():
        if not isinstance(label, str):
            errors.append(
                f"Taxonomy: label for PR type '{pr_type}' must be a string or \"\", got {label!r}"
            )
            continue
        if label and label not in CANONICAL_TYPE_LABELS:
            errors.append(
                f"Taxonomy: label '{label}' for PR type '{pr_type}' is not in the canonical type:* set"
            )
        elif labels is not None and label and label not in labels:
            errors.append(
                f"Taxonomy: label '{label}' for PR type '{pr_type}' not found in labels.yml"
            )

    # Check that pr_title_to_label covers all PR types in the contract
    pr_types_in_contract = set(pr_contract.get("types", []))
    pr_types_in_mapping = set(pr_title_to_label.keys())
    missing_pr_types = pr_types_in_contract - pr_types_in_mapping
    if missing_pr_types:
        errors.append(
            f"Taxonomy: pr_title_to_label missing PR types: {sorted(missing_pr_types)}"
        )

    # Check that issue_to_pr_title covers all issue types in the contract
    issue_to_pr_title = taxonomy.get("issue_to_pr_title", {})
    issue_types_in_contract = set(issue_contract.get("types", {}).keys())
    issue_types_in_mapping = set(issue_to_pr_title.keys())
    missing_issue_types = issue_types_in_contract - issue_types_in_mapping
    if missing_issue_types:
        errors.append(
            f"Taxonomy: issue_to_pr_title missing issue types: {sorted(missing_issue_types)}"
        )

    for issue_type in issue_to_pr_title:
        if issue_type not in issue_types_in_contract:
            errors.append(
                f"Taxonomy: issue_to_pr_title has unknown issue type '{issue_type}'"
            )

    # Check that issue_to_pr_title values are valid PR types or an empty string
    for issue_type, pr_type in issue_to_pr_title.items():
        if not isinstance(pr_type, str):
            errors.append(
                f"Taxonomy: issue_to_pr_title['{issue_type}'] must be a string or \"\", got {pr_type!r}"
            )
            continue
        if pr_type and pr_type not in pr_types_in_contract:
            errors.append(
                f"Taxonomy: issue_to_pr_title['{issue_type}'] = '{pr_type}' "
                f"is not a valid PR type"
            )

    # Check that pr_title_to_branch covers all PR types, and only them
    pr_title_to_branch = taxonomy.get("pr_title_to_branch", {})
    missing_branch_types = pr_types_in_contract - set(pr_title_to_branch.keys())
    if missing_branch_types:
        errors.append(
            f"Taxonomy: pr_title_to_branch missing PR types: {sorted(missing_branch_types)}"
        )
    for pr_type, branch in pr_title_to_branch.items():
        if pr_type not in pr_types_in_contract:
            errors.append(
                f"Taxonomy: pr_title_to_branch has unknown PR type '{pr_type}'"
            )
        if branch and (branch != branch.lower() or " " in branch):
            errors.append(
                f"Taxonomy: invalid branch type '{branch}' for PR type '{pr_type}'"
            )

    return errors


def validate_label_families(labels):
    errors = []
    names = list(labels)

    families = []
    for name in names:
        if "/" in name:
            errors.append(f"Label '{name}': use the ':' family separator, not '/'")
        if ":" not in name:
            errors.append(f"Label '{name}': must be 'family:name'")
            continue
        family = name.split(":", 1)[0]
        if not families or families[-1] != family:
            families.append(family)

    if families != CANONICAL_FAMILIES:
        errors.append(
            f"Labels: families {families} != expected {CANONICAL_FAMILIES}"
        )

    type_labels = [name for name in names if name.startswith("type:")]
    if type_labels != CANONICAL_TYPE_LABELS:
        errors.append(
            f"Labels: type:* {type_labels} != expected {CANONICAL_TYPE_LABELS}"
        )

    priority_labels = [name for name in names if name.startswith("priority:")]
    if priority_labels != CANONICAL_PRIORITY_LABELS:
        errors.append(
            f"Labels: priority:* {priority_labels} != expected "
            f"{CANONICAL_PRIORITY_LABELS}"
        )

    return errors


def validate_label_descriptions(labels):
    errors = []
    for name, description in labels.items():
        if not description.startswith(LABEL_DESCRIPTION_PREFIX):
            errors.append(
                f"Label '{name}': description must start with "
                f"'{LABEL_DESCRIPTION_PREFIX}'"
            )
    return errors


def validate_complexity(contract, labels):
    errors = []
    issue_contract = contract.get("issue", {})
    complexity = issue_contract.get("complexity")
    if not isinstance(complexity, dict):
        errors.append("Complexity: issue.complexity section is missing or invalid")
        return errors

    cardinality = complexity.get("cardinality")
    if cardinality != "at-most-one":
        errors.append(
            f"Complexity: cardinality must be 'at-most-one', got {cardinality!r}"
        )

    required_for = complexity.get("required_for")
    if not isinstance(required_for, list) or "status:ready" not in required_for:
        errors.append(
            "Complexity: required_for must include 'status:ready'"
        )
    elif required_for != ["status:ready"]:
        errors.append(
            f"Complexity: required_for must be exactly ['status:ready'], got {required_for!r}"
        )

    for required_label in required_for or []:
        if labels is not None and required_label not in labels:
            errors.append(
                f"Complexity: required_for label '{required_label}' not found in labels.yml"
            )

    contract_labels = complexity.get("labels")
    if not isinstance(contract_labels, list) or not contract_labels:
        errors.append("Complexity: labels must be a non-empty list")
        return errors

    expected_names = [
        "complexity:low",
        "complexity:medium",
        "complexity:high",
        "complexity:unknown",
    ]
    actual_names = []
    for entry in contract_labels:
        if not isinstance(entry, dict):
            errors.append(f"Complexity: label entry must be a mapping, got {entry!r}")
            continue
        name = entry.get("name")
        description = entry.get("description")
        if not isinstance(name, str) or not name:
            errors.append("Complexity: label entry missing non-empty name")
            continue
        actual_names.append(name)
        if not isinstance(description, str) or not description.strip():
            errors.append(f"Complexity: label '{name}' missing description")
        if labels is not None and name not in labels:
            errors.append(f"Complexity: label '{name}' not found in labels.yml")
        elif labels is not None and description != labels.get(name):
            errors.append(
                f"Complexity: label '{name}' description in labels.yml does not match contract.toml"
            )

    if actual_names != expected_names:
        errors.append(
            f"Complexity: labels {actual_names} != expected {expected_names}"
        )

    if labels is not None:
        standard_complexity = sorted(label for label in labels if label.startswith("complexity:"))
        if standard_complexity != sorted(expected_names):
            errors.append(
                f"Complexity: labels.yml complexity labels {standard_complexity} != expected {sorted(expected_names)}"
            )

    return errors


def main():
    contract = load_contract()
    issue_templates = load_issue_templates()
    pr_templates = load_pr_templates()
    labels = load_labels()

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
        sys.exit(1)
    else:
        print("Contract validation passed.")


if __name__ == "__main__":
    main()
