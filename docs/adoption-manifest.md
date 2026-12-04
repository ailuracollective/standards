# Standards adoption manifest and lockfile

The adoption manifest records the standards configuration a repository wants. The
lockfile records the source revision and modules selected by a completed adoption.
Both are declarative TOML contracts; the CLI that will resolve and apply them is future
work and does not exist yet.

An adopting repository stores these files as:

- `.ailura/standards/manifest.toml` — human-authored desired configuration;
- `.ailura/standards/manifest.lock` — future CLI-generated installed source identity.

The files in [`examples/adoption/`](../examples/adoption/) are schema examples, not an
installed state. Do not copy an example lock as evidence that adoption ran.

## Manifest schema version 1

A manifest has two top-level keys, `schema-version` and `modules`, plus the tables
below. `schema-version` is the integer `1`; no other version is supported. Unknown keys
are errors rather than forward-compatible extension points.

```toml
schema-version = 1
modules = ["github-policy"]

[source]
channel = "release"
version = "^1.0.0"

[project]
type = "single"

[[project.roots]]
path = "."
language = "rust"
structure = "single"

[module-options."github-policy"]
default-pr-template = "inside"

[release]
mode = "grouped"

[publish]
enabled = true

[deploy]
enabled = false
```

### Source selection

`[source]` is required and identifies the Ailura standards source to resolve.

| Key | Required | Rule |
| --- | --- | --- |
| `channel` | yes | `"release"` or `"rolling"`; there is no default. |
| `version` | for `release` | A source version constraint; forbidden for `rolling`. |

A version constraint is one optional operator (`^`, `~`, `=`, `>=`, `<=`, `>`, or `<`)
followed by a semantic version. An omitted operator means an exact version. Versions
use `major.minor.patch`, with optional SemVer prerelease and build suffixes. Schema v1
does not accept wildcards, whitespace, comparator sets, or OR expressions.

`rolling` follows the source branch selected by the future resolver. It must not carry
a version constraint or cause a lockfile to invent a release version.

### Project and language roots

`[project]` is required. `type` classifies the repository layout, and one or more
`[[project.roots]]` entries describe its language roots.

| Root key | Required | Rule |
| --- | --- | --- |
| `path` | yes | A unique, portable repository-relative path; `"."` is the repository root. |
| `language` | yes | `"rust"`, `"node"`, or `"python"`. |
| `structure` | yes | `"single"` for one project/package or `"workspace"` for a workspace root. |
| `members` | for workspaces | Non-empty, unique workspace-member paths or globs relative to the root; forbidden for `structure = "single"`. |

Paths use `/`, cannot be absolute or contain a drive prefix, and cannot contain empty,
`.` or `..` segments. Only a root path may be exactly `"."`. Member entries may also
contain glob metacharacters. Validation concerns their representation, not whether they
exist in the current filesystem.

Project types have these consistency rules:

| `project.type` | Roots and structure |
| --- | --- |
| `single` | Exactly one root with `structure = "single"`. |
| `workspace` | One or more roots, all with the same language, including at least one workspace root. Multiple roots of that language are allowed. |
| `mixed` | Two or more roots in any arrangement not described by `single` or `workspace`. Languages may differ or repeat. |

`mixed` therefore covers both mixed-language repositories and repositories with
multiple independent roots of one language. A root's `structure` describes that root,
not the repository-wide `project.type`.

### Modules and options

`modules` is a required, non-empty array of unique module identifiers. An identifier
contains lowercase ASCII alphanumeric segments separated by `.` or `-`. The schema
checks identifier shape and uniqueness; it does not claim that a module catalog or
resolver exists.

`[module-options]` is optional and defaults to no options. Each child table is named by
a selected module, for example `[module-options."github-policy"]`. Options for an
unselected module are invalid. Option keys are lowercase kebab-case; values are TOML
booleans, strings, numbers, or arrays of those scalar values. Nested tables and date/time
values are reserved for a later schema version. The future module catalog owns the
meaning of each option.

### Release, publish, and deploy

The three capabilities are independent. None selects a module, enables another
capability, or requires a particular project type or language.

| Table | Key | Default | Values |
| --- | --- | --- | --- |
| `[release]` | `mode` | `"disabled"` when the table or key is absent | `"disabled"`, `"grouped"`, or `"independent"` |
| `[publish]` | `enabled` | `false` when the table or key is absent | Boolean |
| `[deploy]` | `enabled` | `false` when the table or key is absent | Boolean |

`grouped` selects one Release Please release for the adopted project; `independent`
selects per-project/package releases. Release Please is not required: omit `[release]`
or use `mode = "disabled"`. Publish and deploy remain opt-in whether release is disabled,
grouped, or independent, and deploy does not require publish.

## Valid manifest examples

Every example is valid schema-v1 TOML. The module identifiers demonstrate the file
contract only; they are not a modular artifact catalog.

| Example | Layout | Capability coverage |
| --- | --- | --- |
| [Rust single](../examples/adoption/manifest/rust-single.toml) | One Rust package | Grouped release and publish |
| [Rust workspace](../examples/adoption/manifest/rust-workspace.toml) | Rust workspace members | Independent release, publish, and deploy |
| [Node.js single](../examples/adoption/manifest/node-single.toml) | One Node.js package | Publish and deploy with release disabled |
| [Node.js workspace](../examples/adoption/manifest/node-workspace.toml) | Node.js workspace members | Grouped release and deploy without publish |
| [Python single](../examples/adoption/manifest/python-single.toml) | One Python package | Deploy without release or publish |
| [Python workspace](../examples/adoption/manifest/python-workspace.toml) | Python workspace members | Independent release and publish |
| [Mixed language](../examples/adoption/manifest/mixed-language.toml) | Node.js, Python, and two Rust roots | Independent release, publish, and deploy |

The mixed example demonstrates that a `mixed` project can repeat a language. A
same-language repository with several workspace roots uses `project.type = "workspace"`;
several independent same-language roots use `mixed`.

## Manifest validation summary

A source validator must reject, at minimum:

- unsupported or non-integer schema versions, missing required fields, and unknown keys;
- malformed source constraints, a missing release constraint, or a rolling constraint;
- empty or duplicate module IDs, malformed IDs, and options for unselected modules;
- missing roots, invalid paths or member globs, duplicate roots or members, and project
  type/root inconsistencies;
- non-Boolean capability flags, invalid release modes, and values of the wrong TOML type.

These are schema checks only. They do not resolve modules, inspect remote state, or
generate or apply artifacts.

## Lock schema version 1

`.ailura/standards/manifest.lock` records the exact source identity and resolved module
IDs from a completed adoption. It deliberately does not repeat the desired project
layout, capability choices, or module options from the manifest.

A released source resolution has this shape:

```toml
schema-version = 1
modules = ["github-policy"]

[source]
version = "1.2.3"
revision = "0123456789abcdef0123456789abcdef01234567"
```

A rolling source resolution omits `source.version`:

```toml
schema-version = 1
modules = ["github-policy"]

[source]
revision = "89abcdef0123456789abcdef0123456789abcdef"
```

| Key | Required | Rule |
| --- | --- | --- |
| `schema-version` | yes | The integer `1`; no other version is supported. |
| `modules` | yes | A non-empty array of unique, lexicographically sorted resolved module identifiers. |
| `source.revision` | yes | The exact immutable Git commit as 40 lowercase hexadecimal characters. |
| `source.version` | released sources only | The exact resolved semantic version, without a constraint operator. Its absence represents a rolling resolution. |

Unknown keys are invalid. In particular, the lock has no artifact inventory, hashes,
timestamps, engine version, verification status, CI result, remote state, label
definitions, or synchronization status.

### Deterministic representation

The future CLI must emit keys in the order shown above: `schema-version`, `modules`,
then `[source]` with optional `version` before `revision`. Module IDs use bytewise
lexicographic order. Generated locks contain no comments, use LF line endings, and end
with one newline. Sorting and formatting happen before writing; no generated content
depends on the time, local filesystem, or remote state after resolution.

### Lock lifecycle

The future CLI creates or updates the lock only after the adoption implementation has
completed successfully. A failed or partial adoption does not leave a new lock claiming
completion. The adopter commits the lock together with the adopted artifacts.

Checks, validation, `overrides.toml`, local label extensions, and changes to remote
labels do not modify the lock. It is neither a CI-success claim nor evidence that remote
labels were synchronized. An actual installed lock is generated, not hand-authored;
manual adopters can read the examples below but must not copy them as an installation
record.

Valid complete-file examples:

- [Released source](../examples/adoption/lock/release.toml)
- [Rolling source](../examples/adoption/lock/rolling.toml)

## Responsibilities of the four records

| Record | Responsibility | Explicitly not responsible for |
| --- | --- | --- |
| `manifest.toml` | Desired source selection, project roots, modules/options, and capabilities | Installed revisions, local deviation reasons, or label definitions |
| `manifest.lock` | Exact resolved source version when applicable, immutable commit, and resolved module IDs | Desired configuration, artifacts, verification, timestamps, or remote state |
| `overrides.toml` | Optional record of approved local deviations and their reasons | Configuring workflows, selecting source/modules, or replacing local `labels.yml` |
| `labels.yml` | Consolidated YAML label record, reconciled with permitted local extensions | Source selection, adoption state, module resolution, or remote synchronization proof |

The [existing override policy](customization.md) is unchanged: `overrides.toml` declares
deviations but configures nothing. Neither the manifest nor the lock duplicates label
definitions. Local label extensions keep their current representation and reconciliation
semantics in `labels.yml`; writing or checking either adoption file does not rewrite
them.
