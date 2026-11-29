# AGENTS.md — Snakemake project

Instructions for coding agents (Claude Code, Codex, Cursor, …) and humans. Procedures live in
`.agents/skills/`, facts in `docs/`, enforcement in `.agent/` (hooks + policy + done.sh).

## Project shape

```
config/            User-editable pipeline configuration
workflow/          Snakefile entry point; rules/*.smk by stage; envs/*.yaml per-rule envs
resources/         Small tracked example inputs only; large inputs stay outside Git
results/           Generated outputs (ignored; never edited by hand)
profiles/          Execution profiles (default = local; add cluster profiles here)
tests/             Workflow/config checks + test_agent_kit.py
docs/              codemap.md, data-management.md
.agents/skills/    add-rule, ship-change (canonical; mirrored to .claude/skills)
.agent/            hooks, policy.yaml, done.sh — the agent control plane
```

## Working rules
1. Read `docs/codemap.md` and the affected rule/config before changing the workflow.
2. Work on a branch; never commit to or push `main`.
3. Keep rules declarative: declare every input, output, param, threads/resources, log, and
   conda/container env. No hidden work in untracked scripts. Use `{threads}` when you set threads.
4. Never commit large data, results, credentials, or `.snakemake/`. Inputs come from config paths.
5. Outputs derive solely from declared inputs, params, software environment, and code.
6. Update `README.md`, `config/config.yaml`, and `docs/codemap.md` when a public interface changes.
7. Never run on a cluster yourself (`sbatch`, `--executor slurm`, cluster profiles): propose the
   command; a human runs it. On HPC, never run workflows on login nodes.

## Definition of done
`bash .agent/done.sh` passes: ruff, `snakemake --lint`, dry-run, pytest, agent-kit self-test.
The Stop hook runs it automatically. Report any scheduler, data, or service you could not exercise.

## Guard rails (enforced)
The guard (`.agent/hooks/pre_tool_guard.py` + `.agent/policy.yaml`) blocks force-push, push to
`main`, `--no-verify`, `.env` access, edits to `results/`/`.snakemake/`, and deleting `resources/`;
it asks before cluster submission, S3 transfers, dependency installs, and edits to config,
profiles, envs, `uv.lock`, or the agent control plane. Claude Code auto mode does not bypass it.
