---
name: pr-writing
description: Write a GitHub pull request that follows the ailuracollective standard.
when_to_use: Use when opening, editing, or reviewing a pull request.
license: MIT
compatibility: Requires the GitHub CLI (gh); without it, ask the developer to open or edit the pull request.
metadata:
  author: Ailura
---

# Write a pull request

Changes land through a pull request, not a direct push to the default branch.

## 1. Prepare the branch and title

- Branch `<type>/<description>`, all lowercase. The type is the title type; never use
  `breaking-change` as a branch type, use the type of the underlying change.
- Title Conventional Commits, `<type>: <summary>`, 15-72 characters. The allowed types
  are `title-types` in `policy.yml` (the template filenames minus the default form); do
  not invent markers such as `!`.
- A change that breaks compatibility uses `breaking-change` as the title type, whatever
  the underlying type; the branch keeps the underlying type.
- Reference the primary issue with `Closes #N`; `Refs #N` only for additional references.
  Before marking the pull request ready, confirm the issue carries `status:ready`, and
  never apply that label yourself.

## 2. Resolve the template from the title

The body template comes from the title type, not the label:
`.github/PULL_REQUEST_TEMPLATE/<type>.md`, with `PULL_REQUEST_TEMPLATE.md` as fallback.

## 3. Fill the body

No H1 in the body: sections at `##`, subsections at `###`.

- `## Summary`: what changed and why, in the imperative, as a short list when it helps,
  with no separate linked-issue heading.
- `## Verification`: evidence that the acceptance criteria hold, not a claim: the command
  and its result, or what you inspected and saw. Give before and after when it applies.
  Name only checks CI does not already run, and never a command the repository cannot run.
- Risk and type-specific sections: fill every heading the template carries, even to say
  "none". For risk, say whether the change is a one-way door and its blast radius.

## 4. Label and open

- Exactly one `type:*` from the title type: `type:feature` for `feat`, `type:bug` for
  `fix`, `type:documentation` for `docs`, `type:task` for the rest; `breaking-change` maps
  to none.
- Additional label families the repository defines are additive: apply them alongside
  `type:*`, never instead of it.
- Open as a draft, and update documentation when public behavior or configuration changed.

## 5. Before marking ready

- Re-read the remote metadata (title, headings, label, linked issue) and confirm every
  applicable check on the head SHA: no failed, missing, pending or unjustified skip.
- Do not apply the maintainer approval label yourself, and do not merge without explicit
  authorization.
