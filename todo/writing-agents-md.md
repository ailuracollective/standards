# Writing AGENTS.md

`AGENTS.md` is read on every task. Treat it as a budget: it carries only rules that
always apply. Anything conditional is a link to `docs/`; anything procedural is a skill.

## Skeleton

```md
# AGENTS.md

One line: what this repository is and who reads this file.

## Context

## Repository

## Invariants

## Editing conventions

## Commands

## Do not
```

Start from `AGENTS.template.md` when the repository is an adopter: the shared sections
are contracts and are kept verbatim.

## Rules

- Budget: about 100-150 lines. Every line added is paid by every task.
- Only always-true rules. If it depends on the task, file, or stack, it belongs in `docs/`.
- Shared sections are a contract: do not rewrite them locally. Record departures in a
  local section with a reason.
- Commands must run as written in this repository. A command that does not run here does
  not belong.
- Link, do not restate: `docs/architecture.md` for the map, `docs/background.md` for the why.
- List cross-file invariants so one change updates every file.

## Where a fact belongs

| Fact                                    | Belongs in                       |
| --------------------------------------- | -------------------------------- |
| Always-true rule or prohibition         | `AGENTS.md`                      |
| Conditional reference, file map, tables | `docs/architecture.md`           |
| Reasoning, trade-offs, history          | `docs/background.md`             |
| Step-by-step procedure for one task     | `.agents/skills/<name>/SKILL.md` |
| Durable conclusion from past sessions   | Engram (`mem_save`)              |

## Checklist

- [ ] No placeholder marker remains.
- [ ] Every linked file exists.
- [ ] Every line is true of this repository.
- [ ] Every command runs here.
- [ ] Nothing conditional is inline.
