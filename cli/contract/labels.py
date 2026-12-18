"""The label vocabulary and the shape rules every label entry follows."""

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
        errors.append(f"Labels: families {families} != expected {CANONICAL_FAMILIES}")

    type_labels = [name for name in names if name.startswith("type:")]
    if type_labels != CANONICAL_TYPE_LABELS:
        errors.append(f"Labels: type:* {type_labels} != expected {CANONICAL_TYPE_LABELS}")

    priority_labels = [name for name in names if name.startswith("priority:")]
    if priority_labels != CANONICAL_PRIORITY_LABELS:
        errors.append(f"Labels: priority:* {priority_labels} != expected " f"{CANONICAL_PRIORITY_LABELS}")

    return errors


def validate_label_descriptions(labels):
    errors = []
    for name, description in labels.items():
        if not description.startswith(LABEL_DESCRIPTION_PREFIX):
            errors.append(f"Label '{name}': description must start with " f"'{LABEL_DESCRIPTION_PREFIX}'")
    return errors
