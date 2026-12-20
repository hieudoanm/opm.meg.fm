# 08 — Tech Stack

Allowed technologies and dependency policy.

## Python (`packages/pipelines/opm.meg`)

- **Python ≥3.12**, managed exclusively by `uv`; `uv.lock` committed;
  `pyproject.toml` is the single project manifest.
- **One distribution, six packages:** hatchling wheel ships
  `src/opm_meg_ai` plus `opm-meg-ai-{fetch,set,train,bench,report}/`
  package dirs; console entry via `python -m opm_meg_ai`.
- **Core dependencies:** `mne==1.13.2`, `numpy>=2.0`, `torch>=2.15`,
  `zarr==3.4.2`, `pyyaml>=6.0`, `matplotlib>=3.8`, `scipy>=1.12`,
  `cloudscraper>=1.2`.
- **Extras:** `dev` = `pytest>=8.0`.
- **Ruff** `line-length 100`, `target-version py312`, rules
  `E,F,I,W,B,UP,C4,SIM` (E501 ignored); isort first-party covers
  `opm_meg_ai*` packages.
- **pytest** `testpaths`-style suite under `tests/` with `pythonpath`
  covering `src` and all five domain package roots; `addopts=-q`.

## TypeScript (`packages/landing`)

- Next.js static export, React, Tailwind CSS, daisyUI, TypeScript,
  pnpm; Node per `.nvmrc` (26.x); Prettier + ESLint via
  `eslint-config-next`.

## Repo tooling

- **Husky** + **lint-staged** + **commitlint** (conventional commits):
  pre-commit runs prettier on web/doc files and
  `uv run --project packages/pipelines/opm.meg --no-sync ruff check --fix` +
  `ruff format` on `*.py`; commit-msg enforces conventional subjects.
- **pnpm workspace** (`packages/*`) at repo root for JS tooling only —
  the Python project is not a pnpm package.
- **Renovate** (`renovate.json`) for dependency updates.
- **Makefile** at repo root dispatches `make run 1..5`, `lint`, `test`,
  `verify`.

## External services

- **OpenNeuro** GraphQL API (`https://openneuro.org/crn/graphql`).
- **MNE** for MEG ingest/QC/filtering (FIF, BTi, CTF `.ds`, EDF, OPM
  formats).
- **PyTorch + torchrun** for distributed pretraining.
- **GitHub Actions** artifacts for inter-job data; **S3-compatible
  object storage** via `DATA_BUCKET_URI` + `AWS_*` secrets for corpus
  tensors and training runs.
- **`gh` CLI** for workflow dispatch from `scripts/`.

## Policy

- Pin dependency versions; regenerate `uv.lock`/`pnpm-lock.yaml` via the
  package manager, never hand-edit.
- No dataset-derived data, credentials, or licences in git.
- Preprocessing configs and training presets are YAML; the CLI accepts
  `--config` overrides rather than hardcoding parameters.
