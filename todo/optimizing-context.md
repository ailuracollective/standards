# Optimizing context

An agent pays for every line it reads. Load the cheapest thing that answers the question,
and only when the question applies.

## Layers

| Layer    | Where                       | Loaded when            | Holds                             |
| -------- | --------------------------- | ---------------------- | --------------------------------- |
| Always   | `AGENTS.md`                 | every task             | invariants and prohibitions       |
| By topic | `docs/*.md`                 | the topic applies      | reference, reasoning, enforcement |
| Opt-in   | `.agents/skills/*/SKILL.md` | the task matches       | step-by-step procedures           |
| Durable  | Engram                      | start or close of work | decisions and findings            |
| Code     | CodeGraph (`.codegraph/`)   | exploring code         | symbols and call paths            |

## Rules

- Search before reading: `rg` for text, CodeGraph for symbols, the docs index for topics.
- Never read as context: lockfiles, `.git/`, caches, build output, vendored trees. Name
  them explicitly in `AGENTS.md`.
- Link instead of copying. A fact repeated in two files goes stale in one of them.
- Keep each file single-purpose, so opening one does not drag in three topics.
- When a task ends with a durable conclusion, save it to Engram: the next session should
  not rediscover it.
- Prefer one thorough call (explore, docs query) over a loop of small reads.

## Smells

- `AGENTS.md` over ~150 lines, or holding anything conditional.
- A `docs/` file that is really a procedure, or a skill that is really reference.
- The same fact in `README.md`, `AGENTS.md` and `docs/`.
- A "read everything" instruction, or a search that starts at the repository root.
- Context that lives only in the conversation, not in Engram or a file.
