"""Command-line entry for the workflow validator."""

import sys

from ..paths import REPO_ROOT
from .checks import validate
from .loading import workflow_files


def main() -> int:
    errors = validate(REPO_ROOT)
    if errors:
        for error in errors:
            print(error)
        print(f"\nWorkflow validation failed: {len(errors)} error(s).", file=sys.stderr)
        return 1
    print(f"Workflow validation passed: {len(workflow_files(REPO_ROOT))} workflows.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
