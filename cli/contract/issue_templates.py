"""Check issue forms against the contract's sections, labels and order."""


def validate_issue_templates(contract, templates, labels):
    errors = []
    issue_contract = contract["issue"]
    common_ids = [s["id"] for s in issue_contract["common"]]
    matched_stems = set()

    for type_name, type_contract in issue_contract["types"].items():
        matching = [(stem, t) for stem, t in templates.items() if t.get("title") == type_contract["title_prefix"]]

        if len(matching) == 0:
            errors.append(
                f"Issue type '{type_name}': no template found with title " f"'{type_contract['title_prefix']}'"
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

        template_labels = set(template.get("labels", []))
        expected_labels = {type_contract["label"], "status:needs-review"}
        if template_labels != expected_labels:
            errors.append(
                f"Issue type '{type_name}': labels {sorted(template_labels)} != expected {sorted(expected_labels)}"
            )

        if template.get("description") != type_contract.get("description"):
            errors.append(
                f"Issue type '{type_name}': template description {template.get('description')!r} "
                f"!= expected {type_contract.get('description')!r}"
            )

        if labels is not None:
            for label in template_labels:
                if label not in labels:
                    errors.append(f"Issue type '{type_name}': label '{label}' not found in labels.yml")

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

        missing = set(expected_sections) - set(actual_sections)
        if missing:
            errors.append(f"Issue type '{type_name}': missing sections {sorted(missing)}")

        unexpected = set(actual_sections) - set(expected_sections)
        if unexpected:
            errors.append(f"Issue type '{type_name}': unexpected sections {sorted(unexpected)}")

        # The set checks above would pass a template with the right sections in
        # the wrong order; the contract fixes the order too.
        if actual_sections != expected_sections:
            errors.append(f"Issue type '{type_name}': sections {actual_sections} != expected {expected_sections}")

        for field, field_id in input_fields:
            is_required = field.get("validations", {}).get("required", False)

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
                actual_label = (field.get("attributes") or {}).get("label")
                expected_label = section_contract.get("label")
                if actual_label != expected_label:
                    errors.append(
                        f"Issue type '{type_name}' field '{field_id}': label {actual_label!r} "
                        f"!= expected {expected_label!r}"
                    )

    unmatched = set(templates.keys()) - matched_stems
    if unmatched:
        errors.append(f"Unmatched issue templates (no contract type): {sorted(unmatched)}")

    return errors
