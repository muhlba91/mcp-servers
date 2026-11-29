# Quality gate of mcp-servers. Run `make check` when a change is finished.

PYTHON       ?= python3
ACTIONLINT   ?= actionlint
MARKDOWNLINT ?= markdownlint-cli2
RUFF         ?= ruff
GITLEAKS     ?= gitleaks

.DEFAULT_GOAL := help
.PHONY: help check lint lint-markdown lint-actions lint-python render render-check test secrets

help:  ## list the targets
	@grep -E '^[a-z-]+:.*## ' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "  make %-14s %s\n", $$1, $$2}'

check: lint render-check test  ## everything a finished change must pass
	@echo "all checks passed"

lint: lint-markdown lint-actions lint-python  ## all linters, read-only

lint-python:  ## ruff on the scripts and tests
	$(RUFF) check .
	$(RUFF) format --check .

lint-actions:  ## actionlint on the workflows
	$(ACTIONLINT) $(wildcard .github/workflows/*.yml)

lint-markdown:  ## markdownlint (.markdownlint.yaml)
	$(MARKDOWNLINT) "**/*.md" "#LICENSE.md" "#.mise" "#node_modules"

render:  ## write the plugin's .mcp.json from servers.json
	$(PYTHON) -m scripts.render render

render-check:  ## fail when the plugin files are inconsistent or out of date
	$(PYTHON) -m scripts.render check

test:  ## unit tests of the renderer
	$(PYTHON) -m unittest discover -s tests -t . -v

secrets:  ## gitleaks over the working tree (.gitleaks.toml)
	$(GITLEAKS) detect --no-git --source . --redact
