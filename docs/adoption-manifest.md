# Standards adoption manifest and lockfile

The adoption manifest records the standards configuration a repository wants. The
lockfile records the exact source revision and resolved modules from a completed
adoption. Both are declarative TOML contracts; the CLI that will resolve and apply
them is future work and does not exist yet.

An adopting repository stores these files as:

- `.ailura/standards/manifest.toml` — human-authored desired configuration;
- `.ailura/standards/manifest.lock` — future CLI-generated installed source identity.

## Manifest schema version 1

A manifest has two required top-level keys, `schema-version` and `modules`, the
required `[source]` and `[project]` tables, and the optional tables below.
`schema-version` is the integer `1`; no other version is supported.

```toml
schema-version = 1
modules = ["github-policy"]

[source]
channel = "release"
version = "^1.0.0"

[project]
type = "single"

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

### Project

`[project]` is required. `type` is a required string that classifies the repository
layout. Schema v1 does not define language roots, workspace member discovery, or
per-language structure in this contract.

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
capability, or requires a particular project type.

| Table | Key | Default | Values |
| --- | --- | --- | --- |
| `[release]` | `mode` | `"disabled"` when the table or key is absent | `"disabled"`, `"grouped"`, or `"independent"` |
| `[publish]` | `enabled` | `false` when the table or key is absent | Boolean |
| `[deploy]` | `enabled` | `false` when the table or key is absent | Boolean |

`grouped` selects one Release Please release for the adopted project; `independent`
selects per-project/package releases. Release Please is not required: omit `[release]`
or use `mode = "disabled"`. Publish and deploy remain opt-in whether release is disabled,
grouped, or independent, and deploy does not require publish.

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

The lock has no artifact inventory, hashes, timestamps, engine version, verification
status, CI result, remote state, or label definitions.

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

A partial adoption that has already changed artifacts must not leave the previous lock
naming its source. Before the failure is reported, the adoption must either restore those
artifacts to the locked state or remove the previous lock.

Checks, local overrides, and changes to remote labels do not modify the lock. It is
neither a CI-success claim nor evidence that remote labels were synchronized. An actual
installed lock is generated, not hand-authored.

## Responsibilities

| Record | Responsibility | Explicitly not responsible for |
| --- | --- | --- |
| `manifest.toml` | Desired source selection, project type, modules/options, and capabilities | Installed revisions, local deviation reasons, or label definitions |
| `manifest.lock` | Exact resolved source version when applicable, immutable commit, and resolved module IDs | Desired configuration, artifacts, verification, timestamps, or remote state |
| `overrides.toml` | Optional record of approved local deviations and their reasons | Configuring workflows, selecting source/modules, or replacing local label state |

The [existing override policy](customization.md) is unchanged: `overrides.toml`
declares deviations but configures nothing. Neither the manifest nor the lock
duplicates label definitions.
