---
name: issue-writing
description: Write a GitHub issue that follows the ailuracollective standard. Use when opening, drafting, or reviewing an issue.
---

# Write an issue

Every issue is the task contract: why the work exists, the observable outcome, what is
included, and how completion is recognized. Describe the desired result, not the
implementation, unless the implementation itself is a requirement.

The templates in `.github/ISSUE_TEMPLATE/` are the reference for the exact fields each
type uses.

## Portable guidance and optional integrations

The portable writing, type and labeling rules below apply on GitHub without Ailura
tooling. Optional integrations, none a prerequisite: the standard templates
(`.github/ISSUE_TEMPLATE/`) when installed, else use the repository's own form; label
automation (`type:*`, `status:needs-review`, `complexity:*`) requires `policy.yml` with
`ailuracollective/actions` and label sync, else apply labels and complexity by hand; and
supplemental guidance (`ailuracollective/standards/todo`), which requires network access
and can be ignored when unavailable.

## 1. Choose exactly one type

| Type          | Template            | `title:`          | Label                |
| ------------- | ------------------- | ----------------- | -------------------- |
| `feat`        | `feat.yml`          | `"feat: "`        | `type:feature`       |
| `fix`         | `bug.yml`           | `"fix: "`         | `type:bug`           |
| `improvement` | `improvement.yml`   | `"improvement: "` | `type:improvement`   |
| `chore`       | `maintenance.yml`   | `"chore: "`       | `type:task`          |
| `test`        | `test.yml`          | `"test: "`        | `type:task`          |
| `docs`        | `docs.yml`          | `"docs: "`        | `type:documentation` |
| `spike`       | `investigation.yml` | `"spike: "`       | `type:task`          |

Do not derive a type from the filename: some are historical (`bug.yml`,
`maintenance.yml`, `investigation.yml`).

## 2. Write the body

Common sections, in the order below. Each one answers a different question, so do not
repeat the same sentence across them:

- **Context** (required): what is true today and why the work exists, with evidence.
  It describes the present, not the target.
- **Goal** (required): the observable outcome, in one sentence. It describes the
  target, not the implementation.
- **Scope** (required): the boundary of what is included. It is not a second goal.
- **Acceptance criteria** (required): verifiable conditions that show the goal is met.
  Each one is checkable, and none is an implementation step.
- **Non-goals**, **Constraints**, **References**: only when they prevent ambiguity.
  Non-goals are explicit exclusions, constraints are limits that change the solution,
  and references are authoritative links or paths (a path is a navigation hint).

Type-specific sections:

- **Bug** (`fix:`): Observed behavior, Expected behavior, Reproduction.
- **Spike** (`spike:`): Question, Deliverable.

Optional sections are conditional: omit them instead of writing "N/A".

Writing principles:

- Prefer outcomes over implementation steps.
- Make the issue understandable without a separate conversation.
- Make acceptance criteria observable and testable.
- Separate included and excluded work explicitly.
- Do not prescribe implementation unless it is a requirement.
- Avoid unnecessary detail; split unrelated work and link dependencies instead of
  duplicating their content.
- A path under References is a navigation hint unless the issue says modifying that
  file is required.

## 3. Classify and label

Issues carry at most one canonical complexity label; `status:ready` requires exactly
one.

- `complexity:low`: scope and approach are clear, with no significant unknowns.
- `complexity:medium`: scope is understood, but there are bounded design choices or
  limited coordination.
- `complexity:high`: significant unknowns, cross-cutting impact, or elevated risk.
- `complexity:unknown`: evidence is insufficient; use it until the evidence supports
  low, medium or high.

With the standard templates and label workflow installed, the template applies the type
label and `status:needs-review` itself, and triage applies one `complexity:*`; otherwise
apply those by hand if the repository uses them. Do not set `status:ready` yourself.
Change labels when evidence changes, and never leave conflicting `complexity:*` labels.

## 4. Before opening

- The title is `<prefix><summary>`, using the template's prefix.
- One type per issue; search for an existing issue first and link it instead of
  duplicating.
- Do not invent repository facts: inspect the referenced files, or state what is
  uncertain.
- With the standard chooser installed, blank issues are disabled.

## 5. Migrating existing issues

Existing issue bodies are not rewritten; only new issues use the current standard, and
old filenames stay as aliases. When adopting complexity labels, audit existing issues,
especially `status:ready`, and add exactly one `complexity:*`; use `unknown` when
evidence is thin and keep only the label the evidence supports.
