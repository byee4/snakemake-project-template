---
name: add-rule
description: Add or change a Snakemake rule/pipeline stage with declared inputs, outputs, params, resources, log and conda env, plus lint, dry-run and a test. Use when the user asks to add a step, rule, or stage to the workflow.
---

# Add a workflow rule

1. Read `docs/codemap.md`, `workflow/Snakefile`, and the nearest `workflow/rules/*.smk`.
2. Put the rule in the stage file it belongs to (or a new `workflow/rules/<stage>.smk` that the
   Snakefile `include:`s). Declare everything: `input`, `output`, `params` (from `config`),
   `threads`, `resources`, `log`, and `conda: "../envs/<env>.yaml"` (or `container:`).
3. Use `{threads}` in the command if `threads` is set. Never hard-code paths; read them from
   `config/config.yaml`. Outputs depend only on declared inputs, params, env, and code.
4. Expose new user choices in `config/config.yaml` (and its schema if present).
5. Add or extend a test in `tests/` (structure check, or a tiny-input run with expected output).
6. Run `bash .agent/done.sh` (ruff, `snakemake --lint`, dry-run, pytest). Fix everything.
7. Update `docs/codemap.md` and the README layout section.

Never run on a cluster (`--executor slurm`, `sbatch`) yourself — propose the command; a human runs it.
