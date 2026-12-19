# Changelog

Notable changes to this project, newest first. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/): group entries under
Added, Changed, Fixed, Removed and Security.

## [Unreleased]

### Added

- Config and sample-sheet schemas (`workflow/schemas/`), checked by `workflow/rules/common.smk` before any rule runs. Unknown config keys, missing or empty sample-sheet columns, unsafe sample IDs and duplicate IDs fail at startup; `tests/test_schemas.py` covers each case.

### Changed

- The example takes its inputs from a sample sheet (`config/samples.tsv`, `tests/fixtures/samples.tsv`) instead of the `example_input` config key. The report for one sample is byte-identical, so `tests/fixtures/expected/report.txt` is unchanged.

### Fixed

- `docs/planning/` no longer links to two ai-kb tutorials that were archived; `SPEC.md` points to its own rules for the AI, and `REGRESSION_CONTRACT.md` explains regression test laundering in place.
