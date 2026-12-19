# Working with packages

A monorepo has many packages but one pull request contract. Say which package a change
touches with labels and paths, not with a new title grammar.

Reference: [pr-writing](../.agents/skills/pr-writing/SKILL.md),
[issue-writing](../.agents/skills/issue-writing/SKILL.md).

## Rules

- Keep the title `<type>: <summary>`. The type resolves the template and the `type:*`
  label; a package is not a type. If the package matters, name it in the summary:
  `feat: add retry to cli client`.
- Add a local `pkg:*` family in the repository's `.github/labels.yml`, one per
  publishable or deployable unit: `pkg:cli`, `pkg:api`. Use the package or directory
  name, lowercase and stable.
- Labels are additive: exactly one `type:*` plus the `pkg:*` that apply. Never replace
  `type:*`, `status:*` or `complexity:*` with a package label.
- On pull requests, apply `pkg:*` whenever the package is unambiguous; on issues, when
  the work targets it. A cross-cutting change gets several or none, not a false one.
- Renaming a package keeps the old name in `aliases`: the sync deletes the old label
  with its associations otherwise.
- Automate by path, not by title: a labeler with `paths:`, CODEOWNERS and per-package
  release configuration already know the package from the changed files.
- Do not create one pull request template per package: the template resolves from the
  title type.

## Smells

- A required scope grammar that nothing validates or routes by.
- One `pkg:*` label per directory level.
- A package label as the only label on a pull request.
