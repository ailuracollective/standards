"""Validate the agent skills' layout and frontmatter."""

import re
from pathlib import Path

import yaml

SKILLS_DIR = ".agents/skills"
SKILL_GLOB = f"{SKILLS_DIR}/*/SKILL.md"
SUPPORT_DIRS = {"references", "scripts", "assets"}
ALLOWED_ENTRIES = {"SKILL.md", *SUPPORT_DIRS}
# The official skill fields, plus the Ailura extensions used here.
ALLOWED_FIELDS = {
    "name",
    "description",
    "when_to_use",
    "argument-hint",
    "arguments",
    "disable-model-invocation",
    "user-invocable",
    "allowed-tools",
    "disallowed-tools",
    "model",
    "effort",
    "context",
    "agent",
    "background",
    "hooks",
    "paths",
    "shell",
    "metadata",
    "license",
    "compatibility",
}
NAME = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
FRONTMATTER = re.compile(r"\A---\n(?P<yaml>.*?)\n---(?:\n|\Z)", re.DOTALL)
MAX_LINES = 500
COMPATIBILITY_MAX = 500
LISTING_MAX = 1536


def _frontmatter(text: str) -> tuple[dict | None, str]:
    match = FRONTMATTER.match(text)
    if not match:
        return None, text
    body = text[match.end() :]
    try:
        data = yaml.safe_load(match.group("yaml"))
    except (yaml.YAMLError, ValueError):
        return None, body
    return (data if isinstance(data, dict) else None), body


def validate_skills(root: Path) -> list[str]:
    errors = []
    skills_dir = root / SKILLS_DIR
    for directory in sorted(skills_dir.glob("*")):
        if directory.is_dir() and not (directory / "SKILL.md").exists():
            errors.append(f"Skills: {directory.relative_to(root)} has no SKILL.md")

    for path in sorted(root.glob(SKILL_GLOB)):
        relative = path.relative_to(root)
        if not path.is_file():
            errors.append(f"Skills: {relative} is not a file")
            continue
        text = path.read_text(encoding="utf-8")
        data, body = _frontmatter(text)

        if data is None:
            errors.append(f"Skills: {relative} has no valid YAML frontmatter")
        else:
            errors.extend(_validate_frontmatter(data, path.parent.name, relative))
        if not body.strip():
            errors.append(f"Skills: {relative} has an empty body")
        if len(text.splitlines()) > MAX_LINES:
            errors.append(f"Skills: {relative} exceeds {MAX_LINES} lines")
        for entry in sorted(path.parent.iterdir()):
            if entry.name not in ALLOWED_ENTRIES:
                errors.append(f"Skills: {relative.parent} has an unexpected entry {entry.name}")
            elif entry.name in SUPPORT_DIRS and not entry.is_dir():
                errors.append(f"Skills: {relative.parent}/{entry.name} is not a directory")
    return errors


def _validate_frontmatter(data: dict, directory: str, relative: Path) -> list[str]:
    errors = []
    non_string = [key for key in data if not isinstance(key, str)]
    if non_string:
        errors.append(f"Skills: {relative} frontmatter keys must be strings: {non_string!r}")
    unknown = sorted(str(key) for key in set(data) - ALLOWED_FIELDS)
    if unknown:
        errors.append(
            f"Skills: {relative} has fields outside the format {unknown}; " "a custom field belongs under metadata"
        )

    name = data.get("name")
    if not isinstance(name, str) or not name:
        errors.append(f"Skills: {relative} is missing name")
    else:
        if not NAME.match(name):
            errors.append(f"Skills: {relative} name {name!r} is not lowercase and hyphenated")
        if name != directory:
            errors.append(f"Skills: {relative} name {name!r} does not match its directory {directory!r}")

    description = data.get("description")
    if not isinstance(description, str) or not description.strip():
        errors.append(f"Skills: {relative} is missing description")
    elif "use when" in description.lower():
        errors.append(f"Skills: {relative} puts the trigger in description; move it to when_to_use")

    for field in ("when_to_use", "license", "compatibility"):
        value = data.get(field)
        if value is not None and (not isinstance(value, str) or not value.strip()):
            errors.append(f"Skills: {relative} {field} must be a non-empty string")

    compatibility = data.get("compatibility")
    if isinstance(compatibility, str) and len(compatibility) > COMPATIBILITY_MAX:
        errors.append(f"Skills: {relative} compatibility exceeds {COMPATIBILITY_MAX} characters")
    when_to_use = data.get("when_to_use")
    if isinstance(description, str):
        listing = len(description) + (len(when_to_use) if isinstance(when_to_use, str) else 0)
        if listing > LISTING_MAX:
            errors.append(f"Skills: {relative} description and when_to_use exceed {LISTING_MAX} characters")

    metadata = data.get("metadata")
    if metadata is not None:
        if not isinstance(metadata, dict):
            errors.append(f"Skills: {relative} metadata must be a mapping")
        elif not all(isinstance(k, str) and isinstance(v, str) for k, v in metadata.items()):
            errors.append(f"Skills: {relative} metadata keys and values must be strings")
    return errors
