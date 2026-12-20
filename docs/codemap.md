# Code map

| Path | Purpose |
| --- | --- |
| `config/config.yaml` | User-facing run inputs and output locations. |
| `config/test.yaml` | Test inputs and outputs; used by `make dry-run` and `make test`. |
| `config/samples.tsv` | Sample sheet: one row per sample (`sample_id`, `input`). |
| `workflow/Snakefile` | Workflow entry point and default target. |
| `workflow/rules/common.smk` | Validates the config and sample sheet against `workflow/schemas/`; defines `SAMPLES`. |
| `workflow/rules/report.smk` | Minimal example rule that produces a report from each sample's input. |
| `workflow/schemas/` | JSON schemas for the config (unknown keys rejected) and one sample-sheet row. |
| `workflow/envs/base.yaml` | Per-rule Conda environment declaration for the example rule. |
| `profiles/default/` | Portable local execution defaults, loaded automatically; builds each rule's conda env. Add a separate site profile for a cluster. |
| `resources/` | Tiny tracked example input; never add large experimental data. |
| `results/` | Generated outputs, ignored by Git. |
| `tests/test_regression.py` | Runs the workflow on the fixture and compares it with the frozen output. |
| `tests/test_rocrate.py` | Builds both RO-Crates offline and checks what they record. |
| `tests/test_schemas.py` | Checks that bad configs and sample sheets fail before any rule runs. |
| `tests/fixtures/` | Test input and `expected/` output; never regenerate to make a test pass. |
| `docs/planning/` | Templates for planning a notebook conversion; delete if unused. |
| `scripts/build_rocrate.py` | Builds the Workflow RO-Crate (release) and Workflow Run RO-Crate (`make run`). |
| `CITATION.cff` | Citation metadata; source of the crates' title, version, license and authors. |
| `.github/workflows/release.yml` | On a `vX.Y.Z` tag: version check, validated crate, attestation, GitHub release. |
| `.pre-commit-config.yaml` | Checks run by `make lint`, at commit time and in CI. |
| `AGENTS.md`, `CLAUDE.md` | Agent instructions (CLAUDE.md imports AGENTS.md). |
| `.agents/skills/` | Agent runbooks (`add-rule`, `ship-change`, `release`); `.claude/skills/` links to them. |
| `.agent/` | Agent hooks, `policy.yaml` and `done.sh`. |
<!-- TEMPLATE-ONLY:START -->
| `scripts/create_project.py` | Devboard-compatible, non-interactive project generator; fills `CITATION.cff`. |
| `tests/test_create_project.py` | Checks the generator's `CITATION.cff` output. |
<!-- TEMPLATE-ONLY:END -->

When adding a pipeline stage, put its rule(s) in `workflow/rules/`, include the
file from `workflow/Snakefile`, expose user choices in `config/config.yaml` and
`workflow/schemas/config.schema.yaml`, and update this map plus the README's layout section.
