# 02 — Features

User-visible behaviour of `opm.meg.fm`.

## Cataloguing and registry

- `catalog` scans the OpenNeuro GraphQL API with `modality=MEG`,
  paginates dataset nodes, fetches recursive snapshot file trees
  concurrently, classifies files, and writes a JSONL catalogue plus a
  `.summary.json` aggregate.
- `update-registry` performs the same scan but emits the YAML dataset
  registry consumed by production workflows — **OPM-MEG only**: it
  writes records flagged `likely_opm`, excluding SQUID-MEG corpora.
  `scripts/update-openneuro-registry.sh` wraps it for operators.
- The checked-in registry `configs/catalog/openneuro_meg.yaml` currently
  contains a single dataset, `ds005107` (OPM-FACE) — the only public
  OpenNeuro MEG dataset flagged OPM; records carry `has_meg`,
  `has_preproc_meg`, `has_meg_sidecars`, `likely_opm`, `meg_inventory`,
  and the classified `files` list.
- MEG file kinds: `raw_meg`, `preproc_meg`, `emptyroom_meg` recordings
  plus `meg_channels`, `meg_events`, `meg_coordsystem`, `meg_scans`,
  `meg_metadata` BIDS sidecars. CTF `.ds` directories count as one
  recording; FIF/BTi/EDF/etc. files classify individually.
- `--max-datasets` / `--dataset-ids` cap smoke and targeted runs;
  file-tree fetch failures are recorded per-dataset (`error` key)
  rather than aborting the catalogue.
- `likely_opm` is a name/path heuristic (OPM, optically pumped,
  fieldline, quspin, etc.) flagging probable OPM-MEG datasets — it is
  the registry inclusion criterion, not just a prioritisation hint.

## Shard planning and download

- `plan` greedily packs selected input files into shards bounded by
  `--shard-gb` (default 25 GB), preferring preprocessed MEG over raw
  fallback (`--prefer preproc|raw`); `--opm-only` (default on) restricts
  entries to `likely_opm` datasets.
- Downloads are parallel, resume via HTTP Range, verify expected sizes,
  and refuse path traversal (`..`, absolute paths). Production runs
  fetch complete snapshot trees internally via `pipeline/download.py`.

## Preprocessing

- `preprocess` and `tensorize-directory` delegate to
  `opm_meg_ai_set.run_pipeline`: MNE ingest (FIF/BTi/CTF/EDF/OPM
  formats), channel QC, 0.1–75 Hz bandpass with 50/60 Hz notch,
  resample to 200 Hz, 8 s windows / 0.5 s patches bookkeeping, and
  Zarr output.
- Each recording produces `signals.zarr` (float32 `(channels, times)`
  chunked array) + `meta.json` (channel names/types, sfreq, windows
  bookkeeping, QC summaries, provenance steps, config echo) mirroring
  the BIDS directory layout under the output root.
- Empty-room recordings are classified but skipped by the preprocess
  stage; `--participant-label` narrows targeted reruns.

## Production orchestration

- `select-production-datasets` emits `{"dataset_count", "dataset_ids"}`
  for catalogued datasets with `raw_meg` recordings (OPM-only by
  default via `--opm-only`; `--include-existing-preproc` also selects
  datasets that already have derivatives).
- `production-preprocess` runs download → preprocess per dataset on a
  storage-backed runner, prints per-dataset status
  (`planned`/`skipped-existing`/`completed`/`failed`), exits non-zero
  on any failure, and supports `--dry-run`.
- `02-openneuro-production.yml` chunks the selection into a bounded
  matrix (`datasets_per_job`) on `[self-hosted,linux,x64,large-storage]`
  runners; `03-meg-targeted-preprocess.yml` reruns explicit
  `dataset_ids` for fixes/config changes.

## Training

- `build-data-config` scans a tensor root for `signals.zarr` +
  `meta.json` pairs and writes the training data YAML (recordings list
  with `path`/`study_id`/`weight`, participant-mode split, weighted
  sampling).
- `make-smoke-recording` writes a deterministic synthetic
  `signals.zarr` + `meta.json` run for hosted smoke training.
- `train-command` renders `torchrun --standalone` for
  `opm_meg_ai_train.training.pretrain` with `--config`, optional
  `--data-config`/`--recording`, `--out`, `--steps`, and
  `--nproc-per-node`; `05-train-foundation.yml` runs smoke (hosted,
  synthetic CPU) or production (self-hosted GPU, `model_config`-style
  config choice) mode.

## Operator surfaces

- `scripts/trigger-workflow.sh` wraps `gh workflow run` with
  `key=value` inputs, `--repo`/`--ref` overrides, `--watch`, `--dry-run`.
- `scripts/pipeline/01–05-*.sh` are numbered wrappers in execution
  order; the root `Makefile` exposes `make run 1..5` with
  `DRY_RUN=1`/`WATCH=1`/`EXTRA_INPUTS`.
- `scripts/update-openneuro-registry.sh` refreshes the dataset
  registry; `scripts/openneuro-dataset-ids.sh` lists IDs.
- Landing page documents the pipeline stages and links the repo.
