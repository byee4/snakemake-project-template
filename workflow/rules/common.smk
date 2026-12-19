"""Validate the config and sample sheet before any rule runs."""

import csv

from snakemake.utils import validate

validate(config, "../schemas/config.schema.yaml")


def load_samples(path):
    """Read the tab-separated sample sheet, check every row, and reject duplicate IDs."""
    with open(path, newline="") as handle:
        rows = list(csv.DictReader(handle, delimiter="\t"))
    if not rows:
        raise ValueError(f"{path}: the sample sheet has no rows")
    for row in rows:
        validate(row, "../schemas/samples.schema.yaml")
    ids = [row["sample_id"] for row in rows]
    duplicates = sorted({i for i in ids if ids.count(i) > 1})
    if duplicates:
        raise ValueError(f"{path}: duplicate sample_id: {', '.join(duplicates)}")
    return rows


SAMPLES = load_samples(config["samples"])
