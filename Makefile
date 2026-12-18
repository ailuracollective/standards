# Shortcuts for this repository. `make help` lists them.
#
# Nothing here is a build: the repository holds the standard and its tooling.
# CI is authoritative; these targets run the same checks locally.

SHELL := bash
.SHELLFLAGS := -eu -o pipefail -c

UV ?= uv
TARGET ?=

.DEFAULT_GOAL := help
.PHONY: help sync hooks commit pre-commit check yaml markdown workflows python \
	shell contract adoption tests format adopt adopt-write clean

help: ## Show this help
	@awk 'BEGIN {FS = ":.*## "}; /^[a-zA-Z_-]+:.*## / {printf "  %-12s %s\n", $$1, $$2}' $(MAKEFILE_LIST)

sync: ## Install the pinned tools
	$(UV) sync

hooks: ## Install the git hooks (lefthook)
	$(UV) run lefthook install

commit: ## Write a commit message with Commitizen
	$(UV) run cz commit

pre-commit: ## Run the pre-commit hook on staged files
	$(UV) run lefthook run pre-commit

check: yaml markdown workflows python shell contract adoption tests ## Run every check

yaml: ## Lint YAML
	$(UV) run yamllint .

markdown: ## Lint Markdown
	$(UV) run rumdl check .

workflows: ## Validate workflow schemas, expressions and invariants
	$(UV) run check-jsonschema --builtin-schema vendor.github-workflows \
		.github/workflows/*.yml templates/.github/workflows/*.yml
	$(UV) run actionlint .github/workflows/*.yml templates/.github/workflows/*.yml
	$(UV) run python -m cli.workflows.cli

python: ## Lint and format-check Python
	$(UV) run pylint cli
	$(UV) run black --check .

shell: ## Lint shell scripts
	$(UV) run shellcheck scripts/*.sh

contract: ## Validate templates against contract.toml
	$(UV) run python -m cli.contract.cli

adoption: ## Validate the adoption manifest
	$(UV) run python -m cli.adoption.cli --check-source

tests: ## Run the test suite
	$(UV) run pytest

format: ## Rewrite YAML, Markdown and Python in place
	git ls-files -z '*.yml' '*.yaml' | xargs -0 $(UV) run yamlfix
	$(UV) run rumdl check --fix .
	$(UV) run black .

adopt: ## Check a target repository (TARGET=../repo)
	@test -n "$(TARGET)" || { echo "TARGET is required: make adopt TARGET=../repo"; exit 1; }
	$(UV) run python -m cli.adoption.cli $(TARGET) --check

adopt-write: ## Copy the standard into a target (TARGET=../repo)
	@test -n "$(TARGET)" || { echo "TARGET is required: make adopt-write TARGET=../repo"; exit 1; }
	$(UV) run python -m cli.adoption.cli $(TARGET) --write

clean: ## Remove Python caches outside .venv
	find . -path ./.venv -prune -o -type d -name __pycache__ -prune -exec rm -rf {} +
