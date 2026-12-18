#!/usr/bin/env python3
"""Tests for the contract checks that span repository files."""

# Pytest injects fixtures as arguments with the same name.
# pylint: disable=redefined-outer-name

import pytest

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
