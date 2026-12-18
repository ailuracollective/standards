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
- State only what an agent cannot find by looking. If a config file, a script or `rg`
  answers it, link that instead.
- List cross-file invariants so one change updates every file.
- Name the high-risk areas: where a mistake is expensive and care pays.

## Where a fact belongs

| Fact                                    | Belongs in                       |
| --------------------------------------- | -------------------------------- |
| Always-true rule or prohibition         | `AGENTS.md`                      |
| Conditional reference, file map, tables | `docs/architecture.md`           |
| Reasoning, trade-offs, history          | `docs/background.md`             |
| Step-by-step procedure for one task     | `.agents/skills/<name>/SKILL.md` |
| Durable conclusion from past sessions   | Engram (`mem_save`)              |

## Adoption checks

Run these before deleting the template banner, then delete the block from the file:

- [ ] No placeholder marker remains anywhere in the file.
- [ ] Every linked file exists at the path given.
- [ ] Every section is true of this repository, with nothing left from the template.
- [ ] Every departure from the standard appears in a local section with a reason.
- [ ] Every command named in the file runs here as written.
- [ ] The repository's own definition of done is recorded, if it has one.
- [ ] Nothing conditional is inline; it links to `docs/` instead.

```sh
grep -nE 'TO[D]O' AGENTS.md                                  # expect no output
grep -oE '\]\([^)]+\)' AGENTS.md | tr -d ']()' | while read -r p; do
  case "$p" in http*|\#*) continue ;; esac
  [ -e "${p%%#*}" ] || echo "MISSING: $p"
done
```
