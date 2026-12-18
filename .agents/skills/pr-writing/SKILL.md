---
name: pr-writing
description: Write a GitHub pull request that follows the ailuracollective standard. Use when opening, editing, or reviewing a pull request.
---

# Write a pull request

Changes land through a pull request, not a direct push to the default branch.

## Portable guidance and optional integrations

The portable branch, title, template and body rules below apply on GitHub without Ailura
tooling. Optional integrations, none a prerequisite: standard templates
(`.github/PULL_REQUEST_TEMPLATE/`) when installed, else use the repository's template; the
policy gate (`policy.yml` + `ailuracollective/actions/pull-request@v2`), which requires
GitHub Actions, configured inputs and comment-token access and enforces the rules only
when present; triage/label sync via `ailuracollective/actions/triage@v2` and
`labels.yml`, else label by hand. When an integration is absent, rules remain reviewer
conventions.

## 1. Prepare the branch and title

- Branch: `<type>/<description>`, all lowercase. The type is the PR title type;
  never use `breaking-change` as a branch type, use the type of the underlying change.
- Title: Conventional Commits, `<type>: <summary>`, 15-72 characters. With the
  standard templates installed, the allowed types are the template filenames in
  `.github/PULL_REQUEST_TEMPLATE/`, minus the default form; otherwise use the
  repository's own title conventions.
- Reference the primary issue with `Closes #N`; with the policy gate installed it must
  carry `status:ready`. Use `Refs #N` only for additional references.

## 2. Resolve the template from the title

With the standard templates installed, the body template comes from the title type,
not from the label: `.github/PULL_REQUEST_TEMPLATE/<type>.md`, with
`PULL_REQUEST_TEMPLATE.md` as the fallback. Otherwise use the repository's own pull
request template at its actual path.

Keep every `##` heading of that template in the body. With the standard templates, the
common headings are `## Summary` and `## Verification`; `## Risk / compatibility`
appears only when the template carries it. A heading the template carries is required
even when the section is optional.

## 3. Fill the body

- `## Summary`: what changed and why, in the imperative, as a short list when it helps.
  Reference the primary issue with `Closes #N` (`Refs #N` for additional references);
  there is no separate linked-issue heading.
- `## Verification`: evidence that the acceptance criteria hold, not a claim: a command
  and its result, or what you inspected and saw. When it applies, give before and after
  (the failing output and the passing one). Name only checks CI does not already run,
  and never a command the repository cannot run.
- Risk and type-specific sections: fill every heading the template carries, with the
  evidence it asks for, even when the answer is "none". For risk, say whether the change
  is a one-way door (hard to reverse) or a two-way one, and its blast radius.

## 4. Label and open

- Exactly one `type:*` label, decided by the title type: `type:feature` for `feat`,
  `type:bug` for `fix`, `type:documentation` for `docs`, and `type:task` for every
  other type. `breaking-change` is the exception: it maps to none.
- Open the pull request as a draft.
- Update documentation when public behavior or configuration changed.

## 5. Before marking ready

- Re-read the remote metadata: title, template headings, label and linked issue.
- Confirm every applicable check on the current head SHA. Do not report completion
  with a failed, missing or pending check, or a skip without an explicit policy
  exception.
- Do not apply the maintainer approval label yourself, and do not merge without
  explicit authorization.
