#!/usr/bin/env python3
"""Tests for the contract checks that span repository files."""

# Pytest injects fixtures as arguments with the same name.
# pylint: disable=redefined-outer-name

import pytest

from cli.contract.inventory import validate_contract_inventory
from cli.contract.issue_templates import validate_issue_templates
from cli.contract.loading import load_contract
from cli.contract.policy_inputs import validate_policy_inputs

CONTRACT = {
    "issue": {
        "types": {
            "bug": {"label": "type:bug"},
            "feature": {"label": "type:feature"},
        },
        "complexity": {"required_for": ["status:ready"]},
    },
    "pr": {"types": ["feat", "fix"]},
}

LABELS = {"type:bug": "", "type:feature": "", "status:needs-review": ""}


def make_policy(**overrides):
    inputs = {
        "title-types": "feat,fix",
        "type-labels": "type:feature,type:bug",
        "approved-label": "status:ready",
        "template-dir": ".github/PULL_REQUEST_TEMPLATE",
        "default-template": ".github/PULL_REQUEST_TEMPLATE/PULL_REQUEST_TEMPLATE.md",
    }
    inputs.update(overrides)
    return {
        "jobs": {
            "pull-request-policy": {"steps": [{"uses": "ailuracollective/actions/pull-request@v2", "with": inputs}]},
            "triage": {
                "steps": [
                    {
                        "uses": "ailuracollective/actions/triage@v2",
                        "with": {"auto-label-name": "status:needs-review"},
                    }
                ]
            },
        }
    }


@pytest.fixture
def root(tmp_path):
    template_dir = tmp_path / ".github" / "PULL_REQUEST_TEMPLATE"
    template_dir.mkdir(parents=True)
    (template_dir / "PULL_REQUEST_TEMPLATE.md").write_text("## Summary\n", encoding="utf-8")
    # An existing file that is not the default form: existence alone must not pass.
    (tmp_path / "README.md").write_text("# Repository\n", encoding="utf-8")
    return tmp_path


def errors(root, policy):
    return validate_policy_inputs(CONTRACT, LABELS, policy, root)


def assert_error(root, policy, fragment):
    found = errors(root, policy)
    assert any(fragment in error for error in found), f"{fragment!r} not in {found!r}"


def test_matching_policy_passes(root):
    assert errors(root, make_policy()) == []


@pytest.mark.parametrize(
    ("overrides", "fragment"),
    [
        ({"title-types": "feat"}, "title-types"),
        ({"type-labels": "type:feature"}, "type-labels"),
        ({"approved-label": "status:needs-review"}, "approved-label"),
        ({"template-dir": ".github/missing"}, "template-dir"),
        ({"template-dir": "."}, "template-dir"),
        ({"default-template": ".github/PULL_REQUEST_TEMPLATE/missing.md"}, "default-template"),
        ({"default-template": "README.md"}, "default-template"),
        ({"enable-body-structure": False}, "enable-body-structure"),
    ],
)
def test_policy_mismatch_is_reported(root, overrides, fragment):
    assert_error(root, make_policy(**overrides), fragment)


def test_unknown_triage_label_is_reported(root):
    policy = make_policy()
    policy["jobs"]["triage"]["steps"][0]["with"]["auto-label-name"] = "status:missing"
    assert_error(root, policy, "auto-label-name")


def test_missing_action_step_is_reported(root):
    policy = make_policy()
    policy["jobs"]["pull-request-policy"]["steps"] = []
    assert_error(root, policy, "no ailuracollective/actions/pull-request step")


def test_inventory_covers_the_canonical_contract():
    assert validate_contract_inventory(load_contract()) == []


def test_undeclared_contract_entry_is_reported():
    contract = load_contract()
    contract["issue"]["types"]["bug"]["new_field"] = "value"
    errors = validate_contract_inventory(contract)
    assert any("issue.types.bug.new_field" in error and "no declared consumer" in error for error in errors)


def test_stale_inventory_entry_is_reported():
    contract = load_contract()
    del contract["issue"]["complexity"]["cardinality"]
    errors = validate_contract_inventory(contract)
    assert any("issue.complexity.cardinality" in error and "no such entry" in error for error in errors)


ISSUE_CONTRACT = {
    "issue": {
        "common": [
            {
                "id": "context",
                "label": "Context",
                "description": "Why the work exists.",
                "required": True,
            }
        ],
        "types": {
            "feature": {
                "title_prefix": "feat: ",
                "label": "type:feature",
                "description": "Add a new capability or behavior.",
            }
        },
    }
}


def make_issue_template(**overrides):
    template = {
        "title": "feat: ",
        "description": "Add a new capability or behavior.",
        "labels": ["type:feature", "status:needs-review"],
        "body": [
            {
                "type": "textarea",
                "id": "context",
                "attributes": {"label": "Context"},
                "validations": {"required": True},
            }
        ],
    }
    template.update(overrides)
    return {"feat": template}


def test_matching_issue_template_passes():
    assert validate_issue_templates(ISSUE_CONTRACT, make_issue_template(), None) == []


def test_issue_template_description_mismatch_is_reported():
    templates = make_issue_template(description="Something else.")
    errors = validate_issue_templates(ISSUE_CONTRACT, templates, None)
    assert any("template description" in error for error in errors)


def test_issue_template_field_label_mismatch_is_reported():
    templates = make_issue_template()
    templates["feat"]["body"][0]["attributes"]["label"] = "Why"
    errors = validate_issue_templates(ISSUE_CONTRACT, templates, None)
    assert any("field 'context': label 'Why' != expected 'Context'" in error for error in errors)
