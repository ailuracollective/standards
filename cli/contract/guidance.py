"""Keep shared agent guidance portable and optional integrations labelled."""

import re
from pathlib import Path

GUIDANCE_HEADING = "## Portable guidance and optional integrations"
REQUIRED_FILES = ("AGENTS.template.md", "docs/architecture.md")
SKILL_GLOB = ".agents/skills/*/SKILL.md"
SECTION = re.compile(rf"^{re.escape(GUIDANCE_HEADING)}\n(?P<body>.*?)(?=^## |\Z)", re.MULTILINE | re.DOTALL)
PREREQUISITES = re.compile("require|prerequisite|needs")
FALLBACK = re.compile("absent|unavailable|without|ignore|instead")


def validate_agent_guidance(root: Path) -> list[str]:
    errors = []
    paths = [root / path for path in REQUIRED_FILES] + sorted(root.glob(SKILL_GLOB))
    for path in paths:
        relative = path.relative_to(root)
        if not path.exists():
            errors.append(f"Guidance: missing {relative}")
            continue
        match = SECTION.search(path.read_text(encoding="utf-8"))
        body = (match.group("body") if match else "").lower()
        if not body.strip():
            errors.append(f"Guidance: {relative} is missing a non-empty '{GUIDANCE_HEADING}' section")
            continue
        checks = (
            ("portable" in body, "does not identify portable guidance"),
            ("optional" in body, "does not identify optional integrations"),
            (PREREQUISITES.search(body), "does not state prerequisites"),
            (FALLBACK.search(body), "does not state fallback behavior"),
        )
        errors.extend(f"Guidance: {relative} {message}" for ok, message in checks if not ok)
    return errors
