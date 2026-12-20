.DEFAULT_GOAL := help
.PHONY: help setup dry-run run crate workflow-crate test lint clean

# Snakemake also loads profiles/default, which builds each rule's conda env.
SNAKEMAKE := uv run snakemake
# Building a crate works offline (e.g. on a cluster node); validating it does not.
RUN_CRATE := uv run python scripts/build_rocrate.py run --configfile config/config.yaml --out results/ro-crate
# The validator downloads the RO-Crate context and profiles, so it needs the network.
VALIDATE := uv run rocrate-validator --no-interactive validate --no-paging

help: ## Show available commands
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "  \\033[36m%-12s\\033[0m %s\\n", $$1, $$2}'

setup: ## Install the locked environment and the Git commit hooks
	uv sync
	@if git config core.hooksPath >/dev/null; then \
		echo "core.hooksPath is set, so pre-commit can't install its hook; run make lint before committing."; \
	else uv run pre-commit install; fi

dry-run: ## Show the test-fixture job graph without writing outputs
	$(SNAKEMAKE) --dry-run --configfile config/test.yaml

run: ## Run the workflow on config/config.yaml (real inputs: ask first) and record it as a crate
	$(SNAKEMAKE) --configfile config/config.yaml
	$(RUN_CRATE)

crate: ## Re-package the last run as a Workflow Run RO-Crate and validate it (needs network)
	$(RUN_CRATE)
	$(VALIDATE) -p workflow-run-crate-0.6 results/ro-crate

workflow-crate: ## Package the workflow code as a validated Workflow RO-Crate in dist/ro-crate
	uv run python scripts/build_rocrate.py workflow --out dist/ro-crate
	$(VALIDATE) -p workflow-ro-crate-1.1 dist/ro-crate

test: ## Run the tests, including the workflow on the test fixture
	uv run pytest -q

lint: ## Run ruff, snakefmt, snakemake --lint and the rule checks
	uv run pre-commit run --all-files

clean: ## Delete only generated results and Snakemake metadata
	rm -rf .snakemake results/report.txt results/test results/ro-crate dist logs
