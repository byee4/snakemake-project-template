#!/usr/bin/env bash
# Definition of done for this repo. Run by the Stop hook, by CI, and by humans.
# Every command must pass before an agent may report a task complete.
set -uo pipefail
cd "$(dirname "$0")/.."
fail=0
run() { echo "+ $*"; "$@" || { echo "FAILED: $*"; fail=1; }; }
if command -v uv >/dev/null; then R="uv run"; else R=""; fi
run $R ruff check .
run $R snakemake --lint --configfile config/config.yaml
run $R snakemake --cores 1 --dry-run --configfile config/config.yaml
run $R pytest -q
python3 -m pytest -q -p no:cacheprovider tests/test_agent_kit.py >/dev/null 2>&1 || { echo 'FAILED: agent kit self-test (tests/test_agent_kit.py)'; fail=1; }
exit $fail
