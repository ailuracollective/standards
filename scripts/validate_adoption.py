#!/usr/bin/env python3
"""Validate adoption examples and reject invalid schema fixtures.

This checker is internal to the standards source repository. It validates the
published contract examples; it is not an adoption resolver or a tool to copy
into adopting repositories.
"""

import re
import sys
import tomllib
from pathlib import Path

REPO_ROOT = Path(__file__).parent.parent
MANIFEST_EXAMPLES = REPO_ROOT / "examples" / "adoption" / "manifest"
LOCK_EXAMPLES = REPO_ROOT / "examples" / "adoption" / "lock"
INVALID_FIXTURES = REPO_ROOT / "tests" / "fixtures" / "adoption" / "invalid"

EXPECTED_MANIFESTS = {
    "mixed-language.toml",
    "node-single.toml",
    "node-workspace.toml",
    "python-single.toml",
    "python-workspace.toml",
    "rust-single.toml",
    "rust-workspace.toml",
}
EXPECTED_LOCKS = {"release.toml", "rolling.toml"}

NUMBER = r"(?:0|[1-9]\d*)"
PRERELEASE = r"(?:0|[1-9]\d*|\d*[a-zA-Z-][0-9a-zA-Z-]*)"
SEMVER = (
    rf"{NUMBER}\.{NUMBER}\.{NUMBER}"
    rf"(?:-{PRERELEASE}(?:\.{PRERELEASE})*)?"
    rf"(?:\+[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*)?"
)
VERSION_CONSTRAINT_RE = re.compile(rf"^(?:\^|~|=|>=|<=|>|<)?{SEMVER}$")
EXACT_VERSION_RE = re.compile(rf"^{SEMVER}$")
MODULE_RE = re.compile(r"^[a-z0-9]+(?:[.-][a-z0-9]+)*$")
OPTION_KEY_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
REVISION_RE = re.compile(r"^[0-9a-f]{40}$")
DRIVE_PREFIX_RE = re.compile(r"^[A-Za-z]:")


def _error(errors, path, message):
    errors.append(f"{path}: {message}")


def _check_keys(value, allowed, required, path, errors):
    if not isinstance(value, dict):
        _error(errors, path, "must be a TOML table")
        return False
    for key in sorted(set(value) - allowed):
        _error(errors, f"{path}.{key}", "unknown key")
    for key in sorted(required - set(value)):
        _error(errors, f"{path}.{key}", "required key is missing")
    return True


def _validate_schema_version(document, path, errors):
    version = document.get("schema-version")
    if type(version) is not int or version != 1:
        _error(errors, f"{path}.schema-version", "must be the integer 1")


def _validate_modules(value, path, errors, *, require_sorted=False):
    if not isinstance(value, list) or not value:
        _error(errors, path, "must be a non-empty array of module identifiers")
        return []
    for index, module in enumerate(value):
        if not isinstance(module, str) or not MODULE_RE.fullmatch(module):
            _error(errors, f"{path}[{index}]", "invalid module identifier")
    strings = [module for module in value if isinstance(module, str)]
    if len(strings) == len(value):
        if len(set(strings)) != len(strings):
            _error(errors, path, "module identifiers must be unique")
        if require_sorted and strings != sorted(strings):
            _error(errors, path, "module identifiers must be lexicographically sorted")
    return strings


def _validate_source_version(value, path, errors, *, exact):
    if not isinstance(value, str):
        _error(errors, path, "must be a string")
        return
    pattern = EXACT_VERSION_RE if exact else VERSION_CONSTRAINT_RE
    if not pattern.fullmatch(value):
        kind = "exact semantic version" if exact else "version constraint"
        _error(errors, path, f"must be a supported {kind}")


def _validate_portable_path(value, path, errors, *, allow_root=False):
    if not isinstance(value, str) or not value:
        _error(errors, path, "must be a non-empty string")
        return
    if value == ".":
        if not allow_root:
            _error(errors, path, 'only a project root may be "."')
        return
    if (
        value.startswith("/")
        or "\\" in value
        or "\x00" in value
        or DRIVE_PREFIX_RE.match(value)
        or any(segment in {"", ".", ".."} for segment in value.split("/"))
    ):
        _error(errors, path, "must be a portable relative path without . or .. segments")


def _validate_module_options(options, modules, path, errors):
    if options is None:
        return
    if not _check_keys(options, set(modules), set(), path, errors):
        return
    selected = set(modules)
    for module, table in options.items():
        option_path = f"{path}.{module}"
        if module not in selected:
            _error(errors, option_path, "options require the module to be selected")
        if not isinstance(table, dict):
            _error(errors, option_path, "must be a TOML table")
            continue
        for key, value in table.items():
            value_path = f"{option_path}.{key}"
            if not OPTION_KEY_RE.fullmatch(key):
                _error(errors, value_path, "option keys must be lowercase kebab-case")
            scalar = type(value) in {bool, str, int, float}
            scalar_array = isinstance(value, list) and all(
                type(item) in {bool, str, int, float} for item in value
            )
            if not scalar and not scalar_array:
                _error(errors, value_path, "must be a scalar or an array of scalar values")


def _validate_roots(roots, path, errors):
    if not isinstance(roots, list) or not roots:
        _error(errors, path, "must be a non-empty array of root tables")
        return []
    summaries = []
    seen_paths = set()
    for index, root in enumerate(roots):
        root_path = f"{path}[{index}]"
        if not _check_keys(
            root,
            {"path", "language", "structure", "members"},
            {"path", "language", "structure"},
            root_path,
            errors,
        ):
            continue
        portable = root.get("path")
        _validate_portable_path(portable, f"{root_path}.path", errors, allow_root=True)
        if isinstance(portable, str):
            if portable in seen_paths:
                _error(errors, f"{root_path}.path", "duplicate project root")
            seen_paths.add(portable)
        language = root.get("language")
        if not isinstance(language, str) or language not in {"rust", "node", "python"}:
            _error(errors, f"{root_path}.language", "must be rust, node, or python")
        structure = root.get("structure")
        if not isinstance(structure, str) or structure not in {"single", "workspace"}:
            _error(errors, f"{root_path}.structure", "must be single or workspace")
        members = root.get("members")
        if structure == "workspace":
            if not isinstance(members, list) or not members:
                _error(errors, f"{root_path}.members", "workspace roots require a non-empty array")
            else:
                for member_index, member in enumerate(members):
                    _validate_portable_path(member, f"{root_path}.members[{member_index}]", errors)
                if all(isinstance(member, str) for member in members) and len(set(members)) != len(members):
                    _error(errors, f"{root_path}.members", "workspace members must be unique")
        elif structure == "single" and "members" in root:
            _error(errors, f"{root_path}.members", "single roots cannot declare workspace members")
        summaries.append({"language": language, "structure": structure})
    return summaries


def _validate_project_type(project_type, roots, path, errors):
    if not isinstance(project_type, str) or project_type not in {"single", "workspace", "mixed"}:
        _error(errors, f"{path}.type", "must be single, workspace, or mixed")
        return
    if not roots:
        return
    language_values = [root["language"] for root in roots]
    structures = [root["structure"] for root in roots]
    is_workspace = (
        all(isinstance(language, str) for language in language_values)
        and len(set(language_values)) == 1
        and "workspace" in structures
    )
    if project_type == "single" and not (len(roots) == 1 and structures[0] == "single"):
        _error(errors, f"{path}.type", "single requires exactly one single root")
    elif project_type == "workspace" and not is_workspace:
        _error(errors, f"{path}.type", "workspace requires one language and at least one workspace root")
    elif project_type == "mixed":
        if len(roots) < 2:
            _error(errors, f"{path}.type", "mixed requires at least two roots")
        elif is_workspace:
            _error(errors, f"{path}.type", "a same-language workspace layout must use workspace")


def _validate_capability(document, name, allowed, required, path, errors):
    value = document.get(name)
    if value is None:
        return
    _check_keys(value, allowed, required, f"{path}.{name}", errors)


def validate_manifest(document, path="manifest.toml"):
    """Return all schema-v1 diagnostics for a parsed manifest."""
    errors = []
    if not _check_keys(
        document,
        {"schema-version", "modules", "source", "project", "module-options", "release", "publish", "deploy"},
        {"schema-version", "modules", "source", "project"},
        path,
        errors,
    ):
        return errors
    _validate_schema_version(document, path, errors)
    modules = _validate_modules(document.get("modules"), f"{path}.modules", errors)

    source = document.get("source")
    if _check_keys(source, {"channel", "version"}, {"channel"}, f"{path}.source", errors):
        channel = source.get("channel")
        if not isinstance(channel, str) or channel not in {"release", "rolling"}:
            _error(errors, f"{path}.source.channel", "must be release or rolling")
        if channel == "release" and "version" not in source:
            _error(errors, f"{path}.source.version", "release sources require a version constraint")
        if channel == "rolling" and "version" in source:
            _error(errors, f"{path}.source.version", "rolling sources cannot declare a version constraint")
        if "version" in source:
            _validate_source_version(source["version"], f"{path}.source.version", errors, exact=False)

    project = document.get("project")
    if _check_keys(project, {"type", "roots"}, {"type", "roots"}, f"{path}.project", errors):
        roots = _validate_roots(project.get("roots"), f"{path}.project.roots", errors)
        _validate_project_type(project.get("type"), roots, f"{path}.project", errors)

    _validate_module_options(document.get("module-options"), modules, f"{path}.module-options", errors)
    _validate_capability(document, "release", {"mode"}, set(), path, errors)
    release = document.get("release")
    if isinstance(release, dict) and "mode" in release:
        mode = release["mode"]
        if not isinstance(mode, str) or mode not in {"disabled", "grouped", "independent"}:
            _error(errors, f"{path}.release.mode", "must be disabled, grouped, or independent")
    for name in ("publish", "deploy"):
        _validate_capability(document, name, {"enabled"}, set(), path, errors)
        capability = document.get(name)
        if isinstance(capability, dict) and "enabled" in capability and type(capability["enabled"]) is not bool:
            _error(errors, f"{path}.{name}.enabled", "must be a Boolean")
    return errors


def validate_lock(document, path="manifest.lock"):
    """Return all schema-v1 diagnostics for a parsed minimal lock."""
    errors = []
    if not _check_keys(
        document,
        {"schema-version", "modules", "source"},
        {"schema-version", "modules", "source"},
        path,
        errors,
    ):
        return errors
    _validate_schema_version(document, path, errors)
    _validate_modules(document.get("modules"), f"{path}.modules", errors, require_sorted=True)
    source = document.get("source")
    if _check_keys(source, {"version", "revision"}, {"revision"}, f"{path}.source", errors):
        if "version" in source:
            _validate_source_version(source["version"], f"{path}.source.version", errors, exact=True)
        revision = source.get("revision")
        if not isinstance(revision, str) or not REVISION_RE.fullmatch(revision):
            _error(errors, f"{path}.source.revision", "must be a full 40-character lowercase Git commit SHA")
    return errors


def _validate_file(path, validator):
    try:
        with path.open("rb") as stream:
            document = tomllib.load(stream)
    except (OSError, tomllib.TOMLDecodeError) as error:
        return [f"{path}: {error}"]
    return validator(document, str(path))


def _check_valid_examples(directory, expected, validator, errors):
    paths = sorted(directory.glob("*.toml"))
    actual = {path.name for path in paths}
    for missing in sorted(expected - actual):
        errors.append(f"{directory / missing}: documented example is missing")
    for path in paths:
        errors.extend(_validate_file(path, validator))
    return len(paths)


def _check_invalid_fixtures(directory, validator, errors):
    paths = sorted(directory.glob("*.toml"))
    if not paths:
        errors.append(f"{directory}: invalid fixture directory is empty or missing")
    for path in paths:
        if not _validate_file(path, validator):
            errors.append(f"{path}: invalid fixture was accepted")
    return len(paths)


def main():
    """Validate all repository examples and fixtures; return a process exit code."""
    errors = []
    manifest_count = _check_valid_examples(MANIFEST_EXAMPLES, EXPECTED_MANIFESTS, validate_manifest, errors)
    lock_count = _check_valid_examples(LOCK_EXAMPLES, EXPECTED_LOCKS, validate_lock, errors)
    invalid_manifest_count = _check_invalid_fixtures(INVALID_FIXTURES / "manifest", validate_manifest, errors)
    invalid_lock_count = _check_invalid_fixtures(INVALID_FIXTURES / "lock", validate_lock, errors)
    if errors:
        print("Adoption validation failed:", file=sys.stderr)
        for error in errors:
            print(f"  - {error}", file=sys.stderr)
        return 1
    print(
        "Adoption validation passed: "
        f"{manifest_count} manifest examples, {lock_count} lock examples, "
        f"{invalid_manifest_count} invalid manifest fixtures and "
        f"{invalid_lock_count} invalid lock fixtures rejected."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
