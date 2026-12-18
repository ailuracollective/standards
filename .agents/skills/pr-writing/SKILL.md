---
name: pr-writing
description: Write a GitHub pull request that follows the ailuracollective standard. Use when opening, editing, or reviewing a pull request.
---

# Write a pull request

Changes land through a pull request, not a direct push to the default branch.

## 1. Prepare the branch and title

- Branch: `<type>/<description>`, all lowercase. The type is the PR title type;
  never use `breaking-change` as a branch type, use the type of the underlying change.
- Title: Conventional Commits, `<type>: <summary>`. The allowed types are the
  template filenames in `.github/PULL_REQUEST_TEMPLATE/`, minus the default form.
- Reference the issue with `Closes #N` or `Refs #N`; it must carry `status:ready`.

## 2. Resolve the template from the title

The body template comes from the title type, not from the label:
`.github/PULL_REQUEST_TEMPLATE/<type>.md`, with
`PULL_REQUEST_TEMPLATE.md` as the fallback.

Keep every `##` heading of that template in the body. The common headings are
`## Summary`, `## Changes` and `## Verification`;
`## Risk / compatibility` and `## Migration` appear only when the template carries
them. A heading the template carries is required even when the contract marks the
section optional.

## 3. Fill the body

- `## Summary`: what changed and why. Reference the issue with `Closes #N` or
  `Refs #N`; there is no separate linked-issue heading.
- `## Changes`: the relevant implementation changes.
- `## Verification`: evidence that the acceptance criteria hold. Name only checks
  CI does not already run, and never a command the repository cannot run.
- Risk, migration and type-specific sections: only when they apply, with the
  evidence the template asks for.

## 4. Label and open

- Exactly one `type:*` label, decided by the title type: `type:feature` for `feat`,
  `type:bug` for `fix`, `type:documentation` for `docs`, `type:task` for every other
  type, and none for `breaking-change`.
- Open the pull request as a draft.
- Update documentation when public behavior or configuration changed.

## 5. Before marking ready

- Re-read the remote metadata: title, template headings, label and linked issue.
- Confirm every applicable check on the current head SHA. Do not report completion
  with a failed, missing or pending check, or a skip without an explicit policy
  exception.
- Do not apply the maintainer approval label yourself, and do not merge without
  explicit authorization.
