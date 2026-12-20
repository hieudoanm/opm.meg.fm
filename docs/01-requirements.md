# 01 — Requirements

## Functional requirements

- **FR-1** `opm-meg-ai catalog` — paginate the OpenNeuro GraphQL API
  (`modality=MEG`), fetch recursive file trees concurrently, classify
  MEG recordings and BIDS-MEG sidecars, and emit a JSONL catalogue +
  `.summary.json`.
- **FR-2** `opm-meg-ai update-registry` — scan the OpenNeuro MEG corpus
  and write the checked-in OPM-MEG dataset registry
  (`configs/catalog/openneuro_meg.yaml`, `likely_opm` records only) for
  reproducible pipeline input.
- **FR-3** `opm-meg-ai inspect-dataset` / `summarize` — inspect one
  record or aggregate a catalogue (dataset/file/byte counts, MEG kind
  inventory, error list).
- **FR-4** `opm-meg-ai plan` — build a deterministic, size-bounded shard
  plan (`--shard-gb`, `--prefer preproc|raw`, raw-fallback flag).
- **FR-5** `opm-meg-ai download` — resumable, size-verified parallel
  downloads with path-traversal-safe destinations; full BIDS snapshot
  downloads for production runs are handled internally by
  `production-preprocess`.
- **FR-6** `opm-meg-ai preprocess` / `tensorize-directory` — delegate to
  `opm_meg_ai_set.run_pipeline` (MNE ingest → QC → filter → Zarr) and
  mirror the BIDS output layout; CTF `.ds` containers are handled as
  single recordings; empty-room calibrations are skipped.
- **FR-7** `opm-meg-ai select-production-datasets` — pick catalogued
  datasets that have raw MEG recordings (optionally requiring missing
  preprocessed derivatives).
- **FR-8** `opm-meg-ai build-data-config` — scan a tensor root for
  `signals.zarr` + `meta.json` runs and emit the training data YAML.
- **FR-9** `opm-meg-ai make-smoke-recording` — write a synthetic
  preprocessed run for hosted smoke training.
- **FR-10** `opm-meg-ai train-command` — render the `torchrun`
  invocation for `opm_meg_ai_train.training.pretrain`.
- **FR-11** `opm-meg-ai production-preprocess` — orchestrate
  download → preprocess per dataset on self-hosted runners with
  `--skip-existing` idempotency and `--dry-run` planning.
- **FR-12** GitHub Actions workflows for CI, weekly cataloguing,
  production/targeted/shard preprocessing, and training — dispatchable
  via `scripts/pipeline/*.sh` and `make run 1..5`.
- **FR-13** Landing page describing the pipeline; canonical branding
  assets pipeline.

## Non-functional requirements

- **NFR-1** One uv project under `packages/pipelines/opm.meg` ships six packages:
  the `opm_meg_ai` orchestrator plus `opm_meg_ai_{fetch,set,train,
bench,report}`; `uv.lock` committed; `uv sync --locked` reproduces CI.
- **NFR-2** Python ≥3.12; heavy deps (`mne`, `torch`, `zarr`) are
  project dependencies because every pipeline stage needs them;
  `dev` extra adds `pytest`.
- **NFR-3** Ruff clean (`line-length 100`, rules `E,F,I,W,B,UP,C4,SIM`);
  pytest suite is metadata/synthetic only — no dataset downloads in
  tests.
- **NFR-4** Deterministic outputs where feasible: catalogues, registries,
  and shard plans are reproducible for identical inputs.
- **NFR-5** Resumable downloads (HTTP Range, `.part` files, size
  verification), path-traversal rejection, and idempotent production
  preprocessing (`--skip-existing`, tensor presence as marker).
- **NFR-6** Corpus-scale work runs only on labelled self-hosted runners
  (`self-hosted,linux,x64,large-storage`, plus `gpu` for shard
  preprocessing and training); hosted runners are limited to CI,
  cataloguing, and smoke runs.
- **NFR-7** Secrets only via GitHub Actions secrets (`AWS_*`); no
  credentials or dataset derivatives in git.
