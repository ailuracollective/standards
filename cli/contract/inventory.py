"""Every contract entry and what consumes it.

A leaf path is one value in contract.toml. Dynamic keys are written `*`: an
issue type name, a PR title type, or an inline table inside a list (`[]`).

The check is exact in both directions: the contract may not hold a path this
inventory does not declare, and the inventory may not declare a path the
contract no longer holds. Adding a field therefore starts by naming its
consumer here, and removing one removes the declaration too.

Kinds of consumer, as used below:

- a check in cli.contract (`issue_templates:`, `pr_templates:`, `complexity:`,
  `taxonomy:`, `policy_inputs:`);
- a gate input, duplicated in policy.yml and cross-checked there;
- a procedure a person or agent follows, which no workflow reads;
- metadata: prose that documents a section for template authors and reviewers.
"""

import re

CONTRACT_INVENTORY = {
    # Issue forms: each entry drives the matching field in .github/ISSUE_TEMPLATE.
    "issue.common[].id": "issue_templates: expected section and order",
    "issue.common[].label": "issue_templates: template field label",
    "issue.common[].description": "metadata: documents the section for template authors",
    "issue.common[].required": "issue_templates: field validations.required",
    "issue.types.*.title_prefix": "issue_templates: template title",
    "issue.types.*.label": "issue_templates: template labels; policy_inputs: type-labels",
    "issue.types.*.description": "issue_templates: template description",
    "issue.types.*.extra[].id": "issue_templates: expected section and order",
    "issue.types.*.extra[].label": "issue_templates: template field label",
    "issue.types.*.extra[].description": "metadata: documents the section for template authors",
    "issue.types.*.extra[].required": "issue_templates: field validations.required",
    # Complexity policy: labels and readiness.
    "issue.complexity.description": "metadata: documents the policy",
    "issue.complexity.cardinality": "complexity: one label at most",
    "issue.complexity.required_for": "complexity: readiness; policy_inputs: approved-label",
    "issue.complexity.labels[].name": "complexity: canonical label set against labels.yml",
    "issue.complexity.labels[].description": "complexity: description cross-checked with labels.yml",
    # Pull request forms.
    "pr.types": "pr_templates: template coverage; taxonomy: mappings; policy_inputs: title-types",
    "pr.common[].label": "pr_templates: headings, order and required",
    "pr.common[].description": "metadata: documents the heading for template authors",
    "pr.common[].required": "pr_templates: required headings",
    "pr.extra.*[].label": "pr_templates: type-specific headings and order",
    "pr.extra.*[].description": "metadata: documents the heading for template authors",
    # Taxonomy and agent rules are procedural: no workflow reads them.
    "taxonomy.issue_to_pr_title.*": "procedure: issue type -> PR title type",
    "taxonomy.pr_title_to_branch.*": "procedure: PR title type -> branch type",
    "taxonomy.pr_title_to_label.*": "procedure: PR title type -> type:* label",
    "agent_contract.rules": "procedure: agent guidance; no workflow reads it",
}


def contract_paths(value, prefix=""):
    """Yield the leaf paths of a parsed TOML document.

    A list of scalars is one entry (`pr.types`); a list of tables yields one
    path per field with `[]` after the list's key (`issue.common[].id`).
    """
    if isinstance(value, dict):
        for key, child in value.items():
            path = f"{prefix}.{key}" if prefix else key
            yield from contract_paths(child, path)
    elif isinstance(value, list):
        if all(not isinstance(item, (dict, list)) for item in value):
            yield prefix
        else:
            for item in value:
                yield from contract_paths(item, f"{prefix}[]")
    else:
        yield prefix


def _matches(pattern, path):
    """Whether a path matches a pattern, `*` standing for any run in a segment."""
    pattern_parts = pattern.split(".")
    path_parts = path.split(".")
    if len(pattern_parts) != len(path_parts):
        return False
    return all(
        re.fullmatch(".*".join(re.escape(part) for part in expected.split("*")), actual)
        for expected, actual in zip(pattern_parts, path_parts)
    )


def validate_contract_inventory(contract):
    errors = []
    actual = set(contract_paths(contract))
    declared = set(CONTRACT_INVENTORY)

    for path in sorted(actual):
        if not any(_matches(pattern, path) for pattern in declared):
            errors.append(
                f"Inventory: contract entry '{path}' has no declared consumer; "
                "add it to cli/contract/inventory.py or remove it"
            )

    for pattern in sorted(declared):
        if not any(_matches(pattern, path) for path in actual):
            errors.append(f"Inventory: '{pattern}' is declared but contract.toml has no such entry")

    return errors
