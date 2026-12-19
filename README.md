# Snakemake Project Template

[![ci](../../actions/workflows/ci.yml/badge.svg)](../../actions/workflows/ci.yml)
[![release](../../actions/workflows/release.yml/badge.svg)](../../releases)
<!-- After the first release, add the badges Zenodo and WorkflowHub give you here:
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.NNNNNNN.svg)](https://doi.org/10.5281/zenodo.NNNNNNN)
[![WorkflowHub](https://img.shields.io/badge/WorkflowHub-NNNN-blue)](https://workflowhub.eu/workflows/NNNN) -->

A small, reproducible starting point for a data-processing workflow built with
[Snakemake](https://snakemake.github.io/). It provides a clear rule/config
layout, an executable example, local execution defaults, CI, and a generator
that Devboard can run non-interactively.

## Quick start

You need [uv](https://docs.astral.sh/uv/) and conda 24.7.1 or newer (for example
[Miniforge](https://github.com/conda-forge/miniforge)); Snakemake 9 uses it to build
each rule's environment.

<!-- TEMPLATE-ONLY:START -->

### From GitHub

Click **Use this template** on GitHub, or run:

```bash
gh repo create my-workflow --template byee4/snakemake-project-template --private --clone
cd my-workflow
```

Then replace the project name in `README.md`, `AGENTS.md` and `config/config.yaml`.

### From the generator

The generator copies the template, replaces its name and initializes Git:

```bash
git clone https://github.com/byee4/snakemake-project-template.git
python3 snakemake-project-template/scripts/create_project.py rnaseq-qc \
  --slug rnaseq-qc --name "RNA-seq QC" --skip-sync --skip-index \
  --author "Ada Lovelace" --orcid 0000-0002-1825-0097
cd rnaseq-qc
```

`--author` and `--orcid` go into `CITATION.cff`; without them it keeps `[NEEDS_INFO]`
markers, which block a release. Use `--github OWNER/REPOSITORY` to create and push a repository, or leave it to
Devboard's opt-in GitHub checkbox. The generator never overwrites an existing
target and leaves the template itself untouched.

<!-- TEMPLATE-ONLY:END -->

### Set up and check

```bash
make setup
make dry-run
make test
```

## What you get

```
config/config.yaml          Run-specific paths and parameters
config/test.yaml            Test configuration pointing at tests/fixtures/
config/samples.tsv          Sample sheet: one row per sample (sample_id, input)
workflow/schemas/           Schemas the config and sample sheet are checked against
workflow/Snakefile          Workflow entry point and default target
workflow/rules/report.smk   Small example rule to replace with your first stage
profiles/default/           Local profile defaults; builds each rule's conda env
resources/example.txt       Tiny tracked input for the example workflow
results/                    Generated outputs (ignored by Git)
tests/                      Workflow checks and the regression test
tests/fixtures/             Test input and its frozen expected output
docs/                       Code map and data-management guidance
docs/planning/              Templates for planning a notebook conversion
scripts/build_rocrate.py    Packages the workflow, or one run of it, as an RO-Crate
CITATION.cff                How to cite the workflow; feeds Zenodo and the RO-Crates
AGENTS.md                   Instructions for coding agents (CLAUDE.md imports it)
```

The starter workflow reads the sample sheet and writes a report of each sample's input.
The config and every sample-sheet row are checked against `workflow/schemas/` before any
rule runs, so a typo in a key or a missing column fails at startup. `make test` runs the workflow
on `tests/fixtures/input.txt` and compares the result byte for byte with
`tests/fixtures/expected/report.txt`. Replace `workflow/rules/report.smk` with
your first scientific or production stage, then replace the fixture and its
expected output to match.

Converting a notebook? Fill the files in [docs/planning](docs/planning/README.md)
first.

## Working with coding agents

`AGENTS.md` holds the rules for any coding agent (Codex, Cursor, Copilot, … read it natively;
`CLAUDE.md` imports it for Claude Code). Rules are enforced, not just written down: `.agent/`
contains hooks that block risky actions (push to `main`, edits to `results/`, cluster submission
without approval), give instant lint feedback, and stop an agent from reporting "done" until
`.agent/done.sh` passes. They're wired up in `.claude/settings.json`, `.codex/hooks.json` and
`.codex/rules/`, and `make setup` installs the pre-commit hook.
Task runbooks live in `.agents/skills/` (`add-rule`, `ship-change`, `release`); `.claude/skills/` links to them.

## Working with the workflow

Edit `config/config.yaml` to define inputs and outputs, then add rules below
`workflow/rules/` and include them from `workflow/Snakefile`. Check every change:

| Command | What it does |
| --- | --- |
| `make lint` | Runs ruff, snakefmt, `snakemake --lint` and rule checks through pre-commit |
| `make dry-run` | Shows the job graph for `config/test.yaml` without running it |
| `make test` | Runs pytest, including the workflow on the test fixture |
| `make run` | Runs the workflow on `config/config.yaml`, then records the run in `results/ro-crate` |
| `make crate` | Rebuilds that run crate and validates it (needs network) |
| `make workflow-crate` | Builds and validates the release crate of the workflow code in `dist/ro-crate` |

CI runs `make lint`, `make dry-run` and `make test` on every pull request, and validates
both crates against the RO-Crate profiles.

## Provenance and releases

Every `make run` writes a [Workflow Run RO-Crate](https://www.researchobject.org/workflow-run-crate/)
to `results/ro-crate/`: the workflow code, the config and sample sheet, each input file the sheet
names, and each output `snakemake --summary` lists, linked by one `CreateAction` with the commit.
Files over 50 MB are not copied; `large_files.tsv` records their path, size and SHA-256.
Keep the crate with the results it describes.

To release, ask your agent to "cut a release" (the `release` skill) or follow its steps: bump
`version` in `pyproject.toml` and `CITATION.cff`, update `CHANGELOG.md`, merge, then push a
`vX.Y.Z` tag. `.github/workflows/release.yml` checks the versions agree, builds and validates a
[Workflow RO-Crate](https://w3id.org/workflowhub/workflow-ro-crate/1.1), signs it with a GitHub
build-provenance attestation and attaches it to a GitHub release; `container.yml` builds and
attests the matching image. Check either with `gh attestation verify <file> --repo OWNER/REPO`.

Three steps need a person once per repository: switch the repository on in
[Zenodo](https://zenodo.org/account/settings/github/) so each release gets a DOI, register the
workflow on [WorkflowHub](https://workflowhub.eu) by uploading the release's `*-ro-crate.zip`,
and paste both badges at the top of this README.

For a cluster or cloud executor, add a separate profile under `profiles/` or in
your local configuration. Keep account identifiers, credentials, and
site-specific settings outside Git. See [data management](docs/data-management.md)
and [the code map](docs/codemap.md) for the project conventions.

<!-- TEMPLATE-ONLY:START -->

## Devboard integration

Devboard registers this template as `snakemake-workflow` in its
`quick_start.types` registry. It calls the generator with the selected target,
slug, and name plus `--skip-sync --skip-beads`, so clicking Create remains fast;
run `make setup` afterward. The generator also supports `--skip-index` for a
fully local manual scaffold and `--github OWNER/REPOSITORY` for a private repo.

<!-- TEMPLATE-ONLY:END -->
