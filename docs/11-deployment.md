# 11 — Deployment

CI, self-hosted runners, artifacts, and GitHub Pages.

## CI (`ci.yml`)

- Triggers: push to `master`, PRs; concurrency group cancels superseded
  runs.
- `lint` job (`ubuntu-latest`): `uvx ruff@0.15.8 check` +
  `format --check` over `packages/pipelines/opm.meg`.
- `test` job: `uv sync --locked --project packages/pipelines/opm.meg` then
  `uv run --no-sync --project packages/pipelines/opm.meg pytest
packages/pipelines/opm.meg/tests/ -q`.
- `ci-landing.yaml`: lint + typecheck + build for `packages/landing` on
  landing-path changes.
- Pre-commit hooks (husky + lint-staged + commitlint) enforce prettier
  and ruff locally before commits reach CI.

## Pipeline workflows

| Workflow                         | Runner                                                                  | Output                                                                                            |
| -------------------------------- | ----------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------- |
| `01-openneuro-meg-catalog.yml`   | `ubuntu-latest`, weekly cron + dispatch                                 | artifact `openneuro-meg-catalog` (catalog JSONL + summary + shard plan)                           |
| `02-openneuro-production.yml`    | plan on `ubuntu-latest`; `[self-hosted,linux,x64,large-storage]` matrix | artifact `production-preprocess-plan`; runs → `storage_root` + optional S3                        |
| `03-meg-targeted-preprocess.yml` | `[self-hosted,linux,x64,large-storage]`                                 | tensors under `storage_root/tensors/meg` + optional S3                                            |
| `04-preprocess-meg.yml`          | hosted smoke / `[self-hosted,linux,x64,gpu,large-storage]` production   | artifacts `preprocess-shard-plan`, `smoke-meg-tensors`; tensors → storage + optional S3           |
| `05-train-foundation.yml`        | hosted smoke / `[self-hosted,linux,x64,gpu,large-storage]`              | artifact `opm-meg-ai-smoke-run`; production trains from `data_root` → `output_root` + optional S3 |
| `ci-landing.yaml`                | `ubuntu-latest` build                                                   | `packages/landing` static export → GitHub Pages                                                   |

## Runner requirements

- Catalog/plan/smoke jobs: standard `ubuntu-latest` hosted runners.
- Preprocess shards: multi-core Linux with fast local NVMe or mounted
  object storage; MNE is CPU-bound. Label
  `self-hosted,linux,x64,large-storage` (+ `gpu` for the
  `04 mode=production` shard workers).
- Training: PyTorch-compatible CUDA drivers; label
  `self-hosted,linux,x64,gpu,large-storage`; storage root
  `/mnt/opm-meg-fm` with `tensors/meg` and `runs/` subtrees.

## Secrets and variables

- Secrets: `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`,
  `AWS_DEFAULT_REGION` (object-store sync; optional).
- Variable: `DATA_BUCKET_URI` (e.g. `s3://bucket/opm-meg-ai`).
- Workflow dispatch inputs carry run parameters (`dataset_ids`,
  `catalog_run_id`, `mode`, `steps`, `config`, …) — prefer inputs over
  repo variables for one-off runs.
- `scripts/trigger-workflow.sh` honours `OPM_MEG_AI_REPO` /
  `OPM_MEG_AI_REF` env overrides for cross-repo/fork dispatch.

## Releases

No packaged releases yet; installation is `uv sync` from source.
`scripts/prerelease`-style release automation is not yet defined for
this repo — add it consistently with `scripts/`, workflows, and CI if
introduced.
