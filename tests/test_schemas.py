"""The config and sample-sheet schemas reject bad input before any rule runs."""

import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def dry_run(tmp_path: Path, sheet: str, extra_config: str = "") -> subprocess.CompletedProcess:
    samples = tmp_path / "samples.tsv"
    samples.write_text(sheet)
    config = tmp_path / "config.yaml"
    config.write_text(f'samples: "{samples}"\n{extra_config}')
    return subprocess.run(
        # `--workflow-profile none`: these checks need no conda environments.
        [sys.executable, "-m", "snakemake", "--dry-run", "--cores", "1",
         "--workflow-profile", "none", "--configfile", "config/test.yaml", str(config)],
        cwd=ROOT,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,  # Snakemake 9 logs errors to stdout
        text=True,
        check=False,
    )


GOOD_SHEET = "sample_id\tinput\nfixture\ttests/fixtures/input.txt\n"


def test_valid_config_and_sheet_pass(tmp_path: Path) -> None:
    result = dry_run(tmp_path, GOOD_SHEET)
    assert result.returncode == 0, result.stdout


def test_unknown_config_key_fails(tmp_path: Path) -> None:
    result = dry_run(tmp_path, GOOD_SHEET, extra_config='projct_name: "typo"\n')
    assert result.returncode != 0
    assert "projct_name" in result.stdout


@pytest.mark.parametrize(
    ("sheet", "message"),
    [
        ("sample_id\nfixture\n", "'input' is a required property"),
        ("sample_id\tinput\nbad id\ttests/fixtures/input.txt\n", "does not match"),
        ("sample_id\tinput\nfixture\t\n", "should be non-empty"),
        ("sample_id\tinput\n", "the sample sheet has no rows"),
        (
            "sample_id\tinput\na\ttests/fixtures/input.txt\na\ttests/fixtures/input.txt\n",
            "duplicate sample_id: a",
        ),
    ],
)
def test_bad_sample_sheet_fails(tmp_path: Path, sheet: str, message: str) -> None:
    result = dry_run(tmp_path, sheet)
    assert result.returncode != 0
    assert message in result.stdout, result.stdout
