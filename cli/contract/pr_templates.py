"""Check pull request templates against the contract's headings and order."""

# The default form is not a title type; it is resolved by the gate fallback.
DEFAULT_PR_TEMPLATE_STEM = "PULL_REQUEST_TEMPLATE"

# The one location the templates are loaded from, and the default form inside it.
PR_TEMPLATE_DIR = ".github/PULL_REQUEST_TEMPLATE"
DEFAULT_PR_TEMPLATE = f"{PR_TEMPLATE_DIR}/{DEFAULT_PR_TEMPLATE_STEM}.md"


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

        extra_sections = pr_contract.get("extra", {}).get(type_name, [])
        extra_labels = [s["label"] for s in extra_sections]

        actual_headings = [line[3:].strip() for line in template.split("\n") if line.startswith("## ")]

        missing = set(required_labels) - set(actual_headings)
        if missing:
            errors.append(f"PR type '{type_name}': missing required headings {sorted(missing)}")

        all_expected = set(common_labels + extra_labels)
        extra = set(actual_headings) - all_expected
        if extra:
            errors.append(f"PR type '{type_name}': unexpected headings {sorted(extra)}")

        # Filtering preserves the template order, so comparing against the
        # contract list checks relative order, not just presence.
        required_in_template = [h for h in actual_headings if h in required_labels]
        if required_in_template != required_labels:
            errors.append(
                f"PR type '{type_name}': required headings {required_in_template} != expected {required_labels}"
            )

        extra_in_template = [h for h in actual_headings if h in extra_labels]
        if extra_in_template != extra_labels:
            errors.append(
                f"PR type '{type_name}': type-specific headings {extra_in_template} != expected {extra_labels}"
            )

    # A template without a contract type is never resolved by the gate, so it would
    # sit in the directory looking authoritative while checking nothing.
    orphans = set(templates) - set(pr_contract["types"]) - {DEFAULT_PR_TEMPLATE_STEM}
    if orphans:
        errors.append(f"Unmatched pull request templates (no contract type): {sorted(orphans)}")

    unknown_extra = set(pr_contract.get("extra", {})) - set(pr_contract["types"])
    if unknown_extra:
        errors.append(f"PR extra sections for unknown types: {sorted(unknown_extra)}")

    # The default form is the fallback body, so it carries the required common
    # headings and nothing outside the common contract.
    default_template = templates.get(DEFAULT_PR_TEMPLATE_STEM)
    if default_template is None:
        errors.append("PR default: no PULL_REQUEST_TEMPLATE.md found")
    else:
        default_headings = [line[3:].strip() for line in default_template.split("\n") if line.startswith("## ")]
        missing = set(required_labels) - set(default_headings)
        if missing:
            errors.append(f"PR default: missing required headings {sorted(missing)}")
        unexpected = set(default_headings) - set(common_labels)
        if unexpected:
            errors.append(f"PR default: headings outside the common contract {sorted(unexpected)}")

    return errors
