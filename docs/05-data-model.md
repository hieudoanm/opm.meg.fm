# 05 — Data Model

Artifacts exchanged between pipeline stages. Normative schemas live in
`packages/pipelines/opm.meg/src/opm_meg_ai/{openneuro, pipeline}/` and
`opm-meg-ai-set/opm_meg_ai_set/`.

## Catalog record (JSONL)

One compact-JSON object per line, sorted by `dataset_id`, written by
`catalog.write_catalog()` alongside `<name>.summary.json`.

```json
{
  "dataset_id": "ds005107",
  "name": "…",
  "created": "…",
  "public": true,
  "modalities": ["meg"],
  "snapshot_tag": "…",
  "snapshot": {
    "subjects": 12,
    "subject_count": 12,
    "sessions": 1,
    "tasks": ["…"],
    "total_files": 1234,
    "total_bytes": 456789
  },
  "meg_inventory": {
    "counts": { "raw_meg": 350, "preproc_meg": 0, "emptyroom_meg": 4 },
    "bytes": { "raw_meg": 29600000000 }
  },
  "has_meg": true,
  "has_preproc_meg": false,
  "has_meg_sidecars": true,
  "likely_opm": true,
  "files": [
    {
      "path": "…",
      "size": 0,
      "kind": "raw_meg",
      "subject": "01",
      "session": "…",
      "task": "…",
      "run": "…",
      "format": "fif"
    }
  ],
  "error": "optional per-dataset file-tree failure"
}
```

`has_meg` is true when any recording kind is present; `likely_opm` is
a name/path heuristic. `datasets_needing_preprocessing()` selects
records with `raw_meg` but no `preproc_meg`; `select-production-datasets`
uses the same predicate plus `--include-existing-preproc`.

## Dataset registry (`configs/catalog/openneuro_meg.yaml`)

Checked-in YAML mapping dataset IDs to metadata, read/written by
`openneuro/registry.py` and consumed by production workflows as the
default dataset set. **OPM-MEG only** — `update-registry` writes
`likely_opm` records; SQUID-MEG datasets are excluded. Refreshed by
`update-registry` / `scripts/update-openneuro-registry.sh`.

## Shard plan (`openneuro_meg_shards.json`)

```json
{
  "version": 1,
  "shard_bytes": 25000000000,
  "preferred_input": "preproc",
  "include_raw_fallback": true,
  "shard_count": 12,
  "entry_count": 3456,
  "total_bytes": 287000000000,
  "shards": [
    { "index": 0, "bytes": 24900000000,
      "entries": [ { "dataset_id", "snapshot_tag", "dataset_name",
                     "path", "size", "url", "kind",
                     "subject", "session", "task", "run" } ] }
  ]
}
```

## Preprocessed run (`signals.zarr` + `meta.json`)

Written by `opm_meg_ai_set.run_pipeline` under
`<output_dir>/<dataset_id>/<snapshot_tag>/<subject>/<session>/<task>/<run>/`
(mirroring BIDS layout):

- `signals.zarr` — Zarr group with `data` float32 `(C, T)` chunked array
  and `sfreq` attribute.
- `meta.json` — provenance: channel names/types, `sfreq`,
  `output_sfreq`, `windows` bookkeeping (`window_s`, `patch_s`,
  `samples_per_window`, `samples_per_patch`, `n_windows`, `n_times`),
  `qc_raw`/`qc_processed` summaries, `events`, `ids`, ordered
  `provenance` step list, and `config` echo.

Preprocess config (`configs/preprocess/meg_baseline.yaml`):
`sfreq_target: 200`, `window_s: 8`, `patch_s: 0.5`, robust normalise +
clip 20, 0.1–75 Hz bandpass, 50/60 Hz notch, optional reference/HFC
denoising (disabled by default for OPM arrays).

## Training data config (generated YAML)

`build-data-config` emits:

```yaml
recordings:
  - path: <abs path to run dir>
    study_id: <first relative path component>
    weight: 1.0
split: { mode: participant, val_fraction: 0.2, seed: 0 }
sampling: { strategy: weighted }
```

Consumed by `opm_meg_ai_train.training.pretrain` via `--data-config`.

## Training config presets (documentation + CLI YAML)

`configs/training/openneuro_foundation.yaml` — masked reconstruction at
`small` preset: batch 8, `max_steps` 20000, huber loss, mask ratio 0.75
random/block-4, patch_samples 100, d_model 128, AdamW lr 4e-4 cosine,
AMP, spike loss 100, window_overlap 0.5. `openneuro_smoke.yaml` is the
hosted-CI variant. Older presets (`opm_merged`, `mendeley_multi`,
`stimulus_*`) are retained for reference but are not wired to current
workflows.

## Production layout

`production-preprocess` uses `storage_root/bids/<dataset>` for
snapshots and `storage_root/tensors/meg/<dataset>/...` for runs; a
completed run directory (with `meta.json`) doubles as the idempotency
marker for `--skip-existing`. Object storage sync targets
`$DATA_BUCKET_URI` when configured.
