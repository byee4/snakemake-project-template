#!/usr/bin/env python3
"""Package this workflow, or one run of it, as an RO-Crate.

  build_rocrate.py workflow --out dist/ro-crate
      Workflow RO-Crate of the tracked workflow code, for a release and WorkflowHub.
  build_rocrate.py run --configfile config/config.yaml --out results/ro-crate
      Workflow Run RO-Crate of the last run: the workflow, its inputs (config, sample sheet and
      every file the sheet names) and the outputs `snakemake --summary` lists. Files larger
      than --max-copy-mb are not copied; large_files.tsv records their path, size and SHA-256.

Title, version, license and authors come from CITATION.cff. Validate a crate with
`rocrate-validator validate -p <profile> <crate>` (see the Makefile's `crate` target).
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import shutil
import subprocess
import sys
from importlib import metadata
from io import StringIO
from pathlib import Path

import yaml
from rocrate.model.contextentity import ContextEntity
from rocrate.model.person import Person
from rocrate.rocrate import ROCrate

ROOT = Path(__file__).resolve().parents[1]
NOW = dt.datetime.now(dt.UTC)
WORKFLOW_PARTS = ("workflow/", "config/", "README.md", "LICENSE", "CITATION.cff")
# Workflow Run Crate builds on Process Run Crate; ro-crate-py adds Workflow RO-Crate itself
# when the workflow is added.
RUN_PROFILES = {
    "Process Run Crate": "https://w3id.org/ro/wfrun/process/0.6",
    "Workflow Run Crate": "https://w3id.org/ro/wfrun/workflow/0.6",
}


def git(*args: str) -> str:
    """Return the stripped stdout of a git command run in the repository root."""
    return subprocess.run(
        ["git", *args], cwd=ROOT, capture_output=True, text=True, check=True
    ).stdout.strip()


def citation() -> dict:
    """Read CITATION.cff."""
    return yaml.safe_load((ROOT / "CITATION.cff").read_text())


def add_people(crate: ROCrate, cff: dict) -> list[Person]:
    """Add each CITATION.cff author as a Person, identified by ORCID when there is one."""
    people = []
    for i, author in enumerate(cff.get("authors", [])):
        name = " ".join(filter(None, [author.get("given-names"), author.get("family-names")]))
        name = name or author.get("name", "")
        ident = author.get("orcid") or f"#author-{i + 1}"
        people.append(crate.add(Person(crate, ident, properties={"name": name})))
    return people


def add_workflow(crate: ROCrate, cff: dict, commit: str):
    """Copy the tracked workflow files into the crate and mark the Snakefile as mainEntity."""
    tracked = git("ls-files", "--", *WORKFLOW_PARTS).splitlines()
    snakefile = "workflow/Snakefile"
    wf = crate.add_workflow(
        ROOT / snakefile, snakefile, main=True, lang="snakemake",
        lang_version=metadata.version("snakemake"),  # the version installed from uv.lock
    )
    wf["name"] = cff["title"]
    wf["version"] = str(cff.get("version", ""))
    wf["identifier"] = commit
    if cff.get("repository-code"):
        wf["url"] = cff["repository-code"]
    for rel in tracked:
        if rel != snakefile:
            crate.add_file(ROOT / rel, rel, properties={"name": rel})
    return wf


def new_crate(cff: dict, name: str, description: str) -> tuple[ROCrate, list[Person]]:
    """Make a crate whose root carries the citation's license and authors."""
    crate = ROCrate()
    crate.name = name
    crate.description = description
    crate.license = f"https://spdx.org/licenses/{cff.get('license', 'NOASSERTION')}"
    crate.datePublished = NOW.date().isoformat()
    people = add_people(crate, cff)
    if people:
        crate.creator = people
    return crate, people


def summary_outputs(configfile: str) -> list[Path]:
    """List the existing outputs Snakemake records for this config."""
    out = subprocess.run(
        [sys.executable, "-m", "snakemake", "--configfile", configfile,
         "--workflow-profile", "none", "--summary"],
        cwd=ROOT, capture_output=True, text=True, check=True,
    ).stdout.splitlines()
    header = next(i for i, line in enumerate(out) if line.startswith("output_file\t"))
    rows = csv.DictReader(out[header:], delimiter="\t")
    return [ROOT / r["output_file"] for r in rows if (ROOT / r["output_file"]).is_file()]


def run_inputs(configfile: str) -> list[Path]:
    """Return the config, its sample sheet and every existing file the sheet names."""
    config = yaml.safe_load((ROOT / configfile).read_text())
    found = [ROOT / configfile]
    sheet = ROOT / config["samples"]
    found.append(sheet)
    with open(sheet, newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            found += [ROOT / v for v in row.values() if v and (ROOT / v).is_file()]
    return list(dict.fromkeys(found))


def sha256(path: Path) -> str:
    """Return a file's SHA-256 hex digest."""
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def build_run(args: argparse.Namespace, cff: dict, commit: str) -> ROCrate:
    """Build a Workflow Run Crate for the last run of ``args.configfile``."""
    dirty = bool(git("status", "--porcelain", "--untracked-files=no"))
    crate, people = new_crate(
        cff,
        f"{cff['title']} run {NOW.date().isoformat()}",
        f"Run of {cff['title']} {cff.get('version', '')} (commit {commit}"
        f"{', uncommitted changes' if dirty else ''}) with {args.configfile}.",
    )
    for name, url in RUN_PROFILES.items():
        crate.add(ContextEntity(crate, url, properties={
            "@type": ["CreativeWork", "Profile"], "name": name, "version": url.rsplit("/", 1)[1],
        }))
    crate.root_dataset["conformsTo"] = [{"@id": url} for url in RUN_PROFILES.values()]
    wf = add_workflow(crate, cff, commit)
    limit = args.max_copy_mb * 1024 * 1024
    large = []

    def add_data(path: Path):
        rel = path.relative_to(ROOT).as_posix()
        existing = crate.dereference(rel)
        if existing is not None:  # e.g. a config file already added with the workflow
            return existing
        if path.stat().st_size > limit:
            large.append((rel, path.stat().st_size, sha256(path)))
            return None
        return crate.add_file(path, rel, properties={"name": rel})

    inputs = [e for e in map(add_data, run_inputs(args.configfile)) if e is not None]
    outputs = [e for e in map(add_data, summary_outputs(args.configfile)) if e is not None]
    if large:
        listing = "path\tbytes\tsha256\n" + "".join(f"{p}\t{b}\t{h}\n" for p, b, h in large)
        outputs.append(crate.add_file(StringIO(listing), "large_files.tsv", properties={
            "name": "large_files.tsv",
            "description": "Files too large to copy: path, size and SHA-256. They stay on project storage.",
        }))
    props = {
        "name": f"Run of {cff['title']}",
        "description": f"snakemake --configfile {args.configfile}",
        "endTime": NOW.isoformat(timespec="seconds"),
    }
    if people:
        props["agent"] = {"@id": people[0].id}
    action = crate.add_action(wf, object=inputs, result=outputs, properties=props)
    crate.root_dataset["mentions"] = [{"@id": action.id}]
    return crate


def main() -> int:
    """Build the requested crate and write it to ``--out``."""
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("kind", choices=("workflow", "run"))
    ap.add_argument("--out", required=True, help="crate directory to (re)create")
    ap.add_argument("--configfile", default="config/config.yaml", help="run only")
    ap.add_argument("--max-copy-mb", type=float, default=50, help="run only")
    args = ap.parse_args()
    cff = citation()
    commit = git("rev-parse", "HEAD")  # the crate lists tracked files, so this must be a git repo
    if args.kind == "workflow":
        crate, _ = new_crate(cff, cff["title"], cff.get("abstract", cff["title"]))
        add_workflow(crate, cff, commit)
    else:
        crate = build_run(args, cff, commit)
    out = Path(args.out)
    if out.exists():
        shutil.rmtree(out)
    crate.write(out)
    print(f"wrote {out}/ro-crate-metadata.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
