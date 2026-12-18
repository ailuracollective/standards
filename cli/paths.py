"""Repository locations, resolved from this file rather than the cwd."""

from pathlib import Path

# `cli/` sits at the repository root, so the root is the package's parent.
REPO_ROOT = Path(__file__).resolve().parents[1]
