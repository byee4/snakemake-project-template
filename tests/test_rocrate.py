"""Build both RO-Crates offline and check the provenance they record.

CI also validates them against the published profiles with rocrate-validator, which needs the
network; these checks run anywhere.
"""

import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "build_rocrate.py"


def build(tmp_path: Path, *args: str) -> dict:
    out = tmp_path / "crate"
    subprocess.run([sys.executable, str(SCRIPT), *args, "--out", str(out)], cwd=ROOT, check=True)
    graph = json.loads((out / "ro-crate-metadata.json").read_text())["@graph"]
    return {entity["@id"]: entity for entity in graph}


def ids(value) -> set[str]:
    return {v["@id"] for v in (value if isinstance(value, list) else [value])}


@pytest.fixture(scope="module")
def fixture_run() -> None:
    """Make sure the fixture run's output exists for `snakemake --summary` to report."""
    if not (ROOT / "results" / "test" / "report.txt").is_file():
        subprocess.run(
            [sys.executable, "-m", "snakemake", "--configfile", "config/test.yaml"],
            cwd=ROOT,
            check=True,
        )


def test_workflow_crate_describes_the_snakefile(tmp_path: Path) -> None:
    crate = build(tmp_path, "workflow")
    root = crate["./"]
    assert root["mainEntity"] == {"@id": "workflow/Snakefile"}
    workflow = crate["workflow/Snakefile"]
    assert "ComputationalWorkflow" in workflow["@type"]
    language = crate[workflow["programmingLanguage"]["@id"]]
    assert language["name"] == "Snakemake" and language["version"]
    assert "https://w3id.org/workflowhub/workflow-ro-crate/1.1" in ids(root["conformsTo"])
    assert {"workflow/rules/report.smk", "config/config.yaml"} <= ids(root["hasPart"])
    assert not any(i.startswith("results/") for i in ids(root["hasPart"]))


def test_run_crate_links_inputs_workflow_and_outputs(tmp_path: Path, fixture_run) -> None:
    crate = build(tmp_path, "run", "--configfile", "config/test.yaml")
    root = crate["./"]
    assert "https://w3id.org/ro/wfrun/workflow/0.6" in ids(root["conformsTo"])
    (action_id,) = ids(root["mentions"])
    action = crate[action_id]
    assert action["@type"] == "CreateAction"
    assert action["instrument"] == {"@id": "workflow/Snakefile"}
    assert {"config/test.yaml", "tests/fixtures/samples.tsv", "tests/fixtures/input.txt"} <= ids(
        action["object"]
    )
    assert ids(action["result"]) == {"results/test/report.txt"}
    assert (tmp_path / "crate" / "results" / "test" / "report.txt").is_file()


def test_large_files_are_listed_not_copied(tmp_path: Path, fixture_run) -> None:
    crate = build(tmp_path, "run", "--configfile", "config/test.yaml", "--max-copy-mb", "0")
    action = crate[next(iter(ids(crate["./"]["mentions"])))]
    assert "large_files.tsv" in ids(action["result"])
    listing = (tmp_path / "crate" / "large_files.tsv").read_text().splitlines()
    assert listing[0] == "path\tbytes\tsha256"
    assert any(line.startswith("results/test/report.txt\t93\t") for line in listing)
    assert not (tmp_path / "crate" / "results").exists()
