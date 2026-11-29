# Base environment for running this workflow on an HPC cluster (e.g. TSCC) with
# Singularity/Apptainer. It holds the locked Python environment from uv.lock
# (Snakemake and its plugins), not the workflow code: run the workflow from your
# checkout and rebuild this image only when dependencies change.
#
# .github/workflows/container.yml builds it on GitHub and publishes it to
# ghcr.io/<owner>/<repo>. On the cluster:
#   singularity pull env.sif docker://ghcr.io/<owner>/<repo>:latest
#   singularity exec env.sif snakemake --cores 1 --configfile config/config.yaml
FROM python:3.12-slim
COPY --from=ghcr.io/astral-sh/uv:0.12.21 /uv /usr/local/bin/uv

ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PROJECT_ENVIRONMENT=/opt/venv \
    PATH=/opt/venv/bin:$PATH

WORKDIR /opt/env
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev --no-install-project

# Command-line tools your rules call (aligners, samtools, ...) go here, e.g.:
# RUN apt-get update && apt-get install -y --no-install-recommends samtools \
#     && rm -rf /var/lib/apt/lists/*

WORKDIR /work
CMD ["snakemake", "--version"]
