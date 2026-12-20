# 03 — User Stories

## Researcher / ML engineer

- **US-1** As an ML engineer, I want a catalogue of OpenNeuro MEG
  datasets with file inventories so that I can judge OPM corpus coverage
  (sensor layouts, raw vs preprocessed) before committing compute.
  _Acceptance:_ `opm-meg-ai catalog --output cat.jsonl` produces a JSONL
  record per dataset plus `cat.jsonl.summary.json`; `summarize` prints
  aggregate counts and per-kind byte totals.
- **US-2** As an ML engineer, I want likely-OPM datasets flagged so that
  OPM-first training prioritises the target sensor modality.
  _Acceptance:_ records carry `likely_opm: true` for OPM-identified
  datasets (e.g. `ds005107` OPM-FACE); `summarize` reports the OPM
  subset count.
- **US-3** As an ML engineer, I want preprocessed `signals.zarr` runs
  ready for `opm_meg_ai_train` so that I can point `--data-config` at a
  generated manifest.
  _Acceptance:_ `preprocess`/`tensorize-directory` emit directories
  containing `signals.zarr` (`data` float32 `(C, T)` chunked) and
  `meta.json`; `build-data-config` enumerates them into a data YAML.

## Ops / platform owner

- **US-4** As an ops owner, I want corpus-scale preprocessing chunked
  across self-hosted runners so that a multi-hour-per-dataset job does
  not block everything else.
  _Acceptance:_ `02-openneuro-production.yml` emits a bounded matrix
  (`datasets_per_job`) on `[self-hosted,linux,x64,large-storage]` and
  runs `production-preprocess` with `--skip-existing`.
- **US-5** As an ops owner, I want tensors synced to object storage so
  that ephemeral runner disks do not lose corpus data.
  _Acceptance:_ workflows `aws s3 sync` tensor outputs to
  `$DATA_BUCKET_URI` when secrets are configured.
- **US-6** As an ops owner, I want smoke runs on hosted runners so that
  pipeline changes are validated without GPU/storage infrastructure.
  _Acceptance:_ `mode=smoke` paths in `04-preprocess-meg` and
  `05-train-foundation` run on `ubuntu-latest`; smoke training uses
  `make-smoke-recording` synthetic data.
- **US-7** As an ops owner, I want targeted reruns for single datasets
  or participants without rescanning the corpus.
  _Acceptance:_ `03-meg-targeted-preprocess.yml` requires
  `dataset_ids` and accepts `participant_label`, `config`, and
  `skip_existing` inputs.

## Visitor

- **US-8** As a visitor, I want a page explaining the pipeline stages
  and links to the repo and the inference package in
  `packages/libs/model` so that I can evaluate the project.
  _Acceptance:_ `packages/landing` builds to a static page describing
  catalog → preprocess → tensorize → train.
