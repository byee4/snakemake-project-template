# Changelog

Notable changes to this project, newest first. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/): group entries under
Added, Changed, Fixed, Removed and Security.

## [Unreleased]

### Added

- Config and sample-sheet schemas (`workflow/schemas/`), checked by `workflow/rules/common.smk` before any rule runs. Unknown config keys, missing or empty sample-sheet columns, unsafe sample IDs and duplicate IDs fail at startup; `tests/test_schemas.py` covers each case.

- Provenance and releases. `make run` records each run as a Workflow Run RO-Crate in `results/ro-crate` (`scripts/build_rocrate.py`); `make workflow-crate` builds the release crate of the workflow code. CI validates both against their RO-Crate profiles with `rocrate-validator`, and `tests/test_rocrate.py` checks them offline.
- `CITATION.cff`, filled in by `create_project.py --author/--orcid` and read by Zenodo and the crates.
- `.github/workflows/release.yml`: a `vX.Y.Z` tag checks that the tag, `CITATION.cff` and `pyproject.toml` agree, then publishes a GitHub release with the validated crate and a signed build-provenance attestation.
- `release` agent skill for cutting a release; README badges and a "Provenance and releases" section.

### Changed

- `container.yml` runs on version tags instead of published releases (a release made by a workflow token can't trigger it) and attests each image it pushes.
- The example takes its inputs from a sample sheet (`config/samples.tsv`, `tests/fixtures/samples.tsv`) instead of the `example_input` config key. The report for one sample is byte-identical, so `tests/fixtures/expected/report.txt` is unchanged.

### Fixed

- `docs/planning/` no longer links to two ai-kb tutorials that were archived; `SPEC.md` points to its own rules for the AI, and `REGRESSION_CONTRACT.md` explains regression test laundering in place.
