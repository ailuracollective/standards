---
name: todo-writing
description: Write guidance files in the todo/ folder with one consistent format.
when_to_use: Use when adding or editing a file in todo/, or when the guidance no longer matches the standard.
license: MIT
metadata:
  author: Ailura
---

# Write guidance

`todo/` holds non-normative advice: how to write documents well, never rules. Keep one
topic per file, and consult the standard for what is required.

## 1. Check what exists

Read `todo/README.md` (its rules and "Consult when" index) and the files closest to the
topic. If another file already covers it, extend or link that one instead of creating a
duplicate.

## 2. Shape the file

Path: `todo/<topic>.md`, lowercase and hyphenated, named after the topic.

```markdown
# <Topic>

One or two lines: what this is and when to consult it.

## Rules

- ...
```

Use only the sections the topic needs; the common ones are `Rules`, `Do not`, `Checklist`,
and `Skeleton` or `Layers` when a shape helps.

## 3. Write

- Advice, never contract: no MUST or SHALL, and point to the standard instead of
  restating it.
- One claim per line, imperative and concrete.
- Link a standard file instead of copying its content.
- Keep it short enough to read in one sitting.
- Stay current: if the advice no longer matches the templates, fix it in the same change.

## 4. Index it

Add the file to the `todo/README.md` table with a one-line "consult when", keeping the
table's order.

## 5. Review

Read it once as a newcomer: does each line change what they do? Remove decoration,
examples that add nothing, and duplicated rules.
