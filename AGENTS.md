# AGENTS.md — Snakemake Project Template

Operating instructions for people and coding agents (Claude Code, Codex, …) working in this
workflow. Keep this file to what an agent can't work out from the code: procedures go in
`.agents/skills/`, facts in `docs/`, enforcement in `.agent/` (hooks + policy).

## Data boundaries

- **Highest expected data class:** <!-- Class 0 (Public; UC P1) | Class 1 (Internal; UC P2) | Class 2 (Controlled; UC P3) | Class 3 (Restricted; UC P4) -->
- **Allowed data:** `tests/fixtures/` and `resources/` (Class 0). <!-- add project-specific paths -->
- **Denied data:** `data/raw/`, `data/restricted/`, and anything outside this repository unless listed above.
- **Secrets:** `.env` stays local and ignored by Git. Never print, paste or commit its contents.

## Working rules

1. Read `docs/codemap.md` and the affected rule/config before changing a workflow.
   When converting a notebook, also read `docs/planning/SPEC.md`, `PARAMS.md` and `dag.yaml`.
2. Create a branch before every feature or bugfix; never commit directly to `main`.
3. Keep rules declarative: declare every input, output, parameter, resource, and
   conda/container environment. Do not hide workflow work in untracked scripts.
4. Never commit large source data, generated results, credentials, or `.snakemake/`.
   Document data acquisition and use config paths or environment variables instead.
5. Make every rule reproducible: outputs must derive solely from declared inputs,
   params, software environment, and code.
6. Update `README.md`, `config/config.yaml`, and `docs/codemap.md` when a public
   pipeline interface, input, output, or invocation changes.
7. Do not invent parameters, thresholds or accessions; write `[NEEDS_INFO: ...]` instead.
8. Never regenerate `tests/fixtures/expected/` to make a failing test pass. Explain
   the difference and let a person decide.
9. Do not use container tags named `latest`, `pip`/`conda install` inside a rule, or
   cluster paths (`/scratch`, `/oasis`, `/tscc`) outside config. `make lint` checks these.
10. Push feature branches and open PRs without asking. Ask a person before merging, sending data to an external
    service, running the workflow on real data (`make run` or a cluster profile),
    deleting files, or changing `.github/`.

## Before reporting a change complete

`bash .agent/done.sh` must pass (ruff, `snakemake --lint`, a dry run and `pytest`, which runs
the workflow on the test fixture); the Stop hook runs it for you. Report each command and its
result. Describe any test data, external service, or scheduler requirement that could not be
exercised. When you stop, list the files you changed and any `[NEEDS_INFO: ...]` markers you left.

## Guard rails (enforced)

`.agent/hooks/pre_tool_guard.py` with `.agent/policy.yaml` blocks force-push, push to `main`,
`--no-verify`, `.env` access, edits to `results/` and `.snakemake/`, and deleting `resources/`.
It asks before merging, pushing tags, discarding uncommitted work, recursive deletes, cluster
submission (`sbatch`, `srun`, `--executor slurm`, cluster profiles), S3 transfers, and edits to
the agent config (`.agent/`, `.agents/`, `.claude/`, `.codex/`, `.github/`). This holds in Claude
Code's auto mode; Codex prompts via `.codex/rules/policy.rules` or stops.
