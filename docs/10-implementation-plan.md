# 10 — Implementation Plan

Phased delivery, mapped to what exists today.

## Phase 1 — Catalogue and registry (done)

- `openneuro/` client, BIDS-MEG file classification, JSONL catalogue,
  summary, YAML registry read/write, `likely_opm` heuristic.
- `catalog`, `update-registry`, `inspect-dataset`, `summarize` CLI
  commands; weekly `01-openneuro-meg-catalog.yml`; OPM-only registry
  seeded with `ds005107` (OPM-FACE).

## Phase 2 — Plan, download, preprocess (done)

- Deterministic shard planner, resumable downloader, shard
  download/preprocess commands, `select-production-datasets`,
  `tensorize-directory`, `production-preprocess`.
- `04-preprocess-meg.yml` smoke/production modes; `03` targeted
  reruns.

## Phase 3 — Production orchestration (done)

- `02-openneuro-production.yml` self-hosted matrix workflow,
  `production.py` download→preprocess per dataset, `--skip-existing`
  idempotency, object-storage sync hooks.

## Phase 4 — Training and dispatch (done)

- `opm_meg_ai_train` masked-reconstruction trainer, `build-data-config`,
  `make-smoke-recording`, `train-command`, `05-train-foundation.yml`
  (smoke hosted / production GPU), `scripts/pipeline/01–05` wrappers,
  root `Makefile`, landing site.

## Phase 5 — Corpus run (operator-gated)

- Register self-hosted runners (`self-hosted,linux,x64,gpu,
large-storage`), configure `AWS_*` secrets and `DATA_BUCKET_URI`; run
  catalog → production → preprocess → train at corpus scale.

## Known gaps / next candidates

- Corpus-scale production run not yet executed; tensor corpus does not
  exist yet.
- `likely_opm` is a heuristic — a curated OPM dataset list (licences,
  sensor counts) would improve prioritisation.
- Empty-room MEG is classified but unused; could feed denoising
  (signal-space separation / reference regression) later.
- Older training presets (`opm_merged`, `mendeley_multi`,
  `stimulus_*`) predate the OpenNeuro-only restructure and are retained
  for reference only.
- Non-MEG modalities (fMRI/EEG/fNIRS/iEEG) remain supported inside
  `opm_meg_ai_set`/`opm_meg_ai_train` but are out of scope for the
  current OpenNeuro-MEG workflows.
