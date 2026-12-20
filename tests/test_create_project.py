"""The generator fills CITATION.cff with the new project's identity."""

import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]


def generate(target: Path, *extra: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "create_project.py"), str(target),
         "--slug", "rnaseq-qc", "--name", "RNA-seq QC", "--skip-sync", "--skip-index", *extra],
        capture_output=True, text=True, check=False,
    )


def test_citation_gets_author_orcid_and_repository(tmp_path: Path) -> None:
    target = tmp_path / "rnaseq-qc"
    result = generate(target, "--author", "Ada O'Neil Lovelace",
                      "--orcid", "https://orcid.org/0000-0002-1825-0097")
    assert result.returncode == 0, result.stderr
    cff = yaml.safe_load((target / "CITATION.cff").read_text())
    assert cff["title"] == "RNA-seq QC"
    assert cff["version"] == "0.1.0"
    assert cff["authors"] == [{
        "given-names": "Ada O'Neil", "family-names": "Lovelace",
        "orcid": "https://orcid.org/0000-0002-1825-0097",
    }]
    assert cff["repository-code"].endswith("/rnaseq-qc")
    assert not (target / "tests" / "test_create_project.py").exists()


def test_citation_without_author_is_marked_needs_info(tmp_path: Path) -> None:
    target = tmp_path / "rnaseq-qc"
    assert generate(target).returncode == 0
    assert "[NEEDS_INFO: given name]" in (target / "CITATION.cff").read_text()


def test_bad_orcid_fails_before_copying(tmp_path: Path) -> None:
    target = tmp_path / "rnaseq-qc"
    result = generate(target, "--orcid", "1234")
    assert result.returncode == 2 and "--orcid" in result.stderr
    assert not target.exists()
