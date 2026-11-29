#!/usr/bin/env bash
# Definition of done for this repo. Run by the Stop hook, by CI, and by humans.
# Every command must pass before an agent may report a task complete.
set -uo pipefail
cd "$(dirname "$0")/.."
fail=0
run() { echo "+ $*"; "$@" || { echo "FAILED: $*"; fail=1; }; }
if command -v uv >/dev/null; then R="uv run"; else R=""; fi
run $R ruff check .
run $R snakemake --lint --configfile config/test.yaml
run $R snakemake --cores 1 --dry-run --configfile config/test.yaml
run $R pytest -q
exit $fail
