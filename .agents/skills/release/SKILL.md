---
name: release
description: Cut a versioned release of this workflow — bump the version, update CHANGELOG and CITATION.cff, check the crates, and push the tag that publishes a GitHub release with a validated RO-Crate, signed provenance and (with Zenodo on) a DOI. Use when the user asks to release, tag, version, or get a DOI for the workflow.
---

# Release the workflow

A tag `vX.Y.Z` on `main` runs `.github/workflows/release.yml` (crate + attestation + GitHub
release) and `container.yml` (image + attestation). Zenodo mints the DOI from the release.

1. **Preconditions.** On an up-to-date `main` with a clean tree and green CI. If not, stop and say why.
2. **One-time setup** (ask the user; you can't do these): Zenodo GitHub integration switched on
   for this repository; the lab's WorkflowHub team joined. Skip if already done.
3. **Version.** Ask for the bump if the user didn't give one: major for a changed config or output
   contract, minor for a new rule or output, patch for fixes. Never reuse a tag.
4. **Edit on a branch** (`<user>/release-vX.Y.Z`):
   - `pyproject.toml` `version` and `CITATION.cff` `version` → `X.Y.Z`; `CITATION.cff` has every
     contributor with an ORCID and no `[NEEDS_INFO]`.
   - `CHANGELOG.md`: move *Unreleased* under `## [X.Y.Z] - YYYY-MM-DD`.
5. **Check.** `bash .agent/done.sh` and `make workflow-crate` must pass. Paste both results.
6. **PR.** Open it as in `ship-change`. A person merges it.
7. **Tag** after the merge, on `main`: `git tag -a vX.Y.Z -m "vX.Y.Z" && git push origin vX.Y.Z`.
   The guard asks the user before the push; that approval is the release decision.
8. **Report.** Link the release run and the GitHub release. Tell the user what remains manual:
   the Zenodo DOI badge in `README.md` (first release only) and uploading the release's
   `*-ro-crate.zip` to WorkflowHub (or importing the repository there).

Never: tag from a branch, move or delete a published tag, or edit `.github/` as part of a release.
