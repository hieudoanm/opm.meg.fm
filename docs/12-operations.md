# 12 — Operations

Operations: monitoring, security, data handling, rollback.

## Monitoring

- Workflow runs are the observability surface: `gh run list`/`gh run
watch` via `scripts/trigger-workflow.sh --watch` or `make run N
WATCH=1`.
- `production-preprocess` prints per-dataset status
  (`planned`/`skipped-existing`/`completed`/`failed`) and exits
  non-zero if any dataset fails — chunk matrices (`datasets_per_job`)
  bound blast radius.
- Catalog `.summary.json` records per-dataset `error` entries for
  file-tree failures without aborting the scan.

## Artifacts and retention

| Artifact                                    | Retention | Contents                             |
| ------------------------------------------- | --------- | ------------------------------------ |
| `openneuro-meg-catalog`                     | 30 d      | catalog JSONL + summary + shard plan |
| `production-preprocess-plan`                | 7 d       | dataset chunks for the matrix        |
| `preprocess-shard-plan`                     | 7 d       | shard indices                        |
| `smoke-meg-tensors`, `opm-meg-ai-smoke-run` | default   | smoke outputs                        |

GitHub artifacts expire and are unsuitable for terabyte corpora —
tensor outputs sync to `DATA_BUCKET_URI` object storage instead.

## Security

- **Secrets:** only GitHub Actions secrets (`AWS_*`); never printed or
  committed.
- **Path safety:** downloads reject absolute paths and `..` traversal.
- **Licences:** public OpenNeuro access does not imply redistribution
  rights — review dataset licences before copying derivatives into
  shared storage.
- **Provenance:** every `meta.json` carries an ordered `provenance`
  step list, config echo, QC summaries, and source identifiers.

## Data handling

- Raw BIDS snapshots stay on runner scratch storage
  (`storage_root/bids`); only preprocessed `signals.zarr` +
  `meta.json` runs are retained/synced under `tensors/meg`.
- `--skip-existing` treats a completed run directory as the idempotency
  marker; reruns skip finished datasets/recordings.
- `--participant-label` and `--dataset-ids` bound targeted reruns.
- Empty-room recordings are classified but skipped — they are audit
  data, not participant signals.

## Failure modes and recovery

- **Catalog partial failure:** per-dataset `error` keys; rerun is cheap
  (metadata only).
- **Download interruption:** `.part` files resume via HTTP Range.
- **Preprocess failure:** dataset marked `failed`; rerun skips
  `completed`/`skipped-existing` datasets; `03-meg-targeted-preprocess`
  reruns explicit IDs with a different `config`.
- **Shard plan drift:** plans are deterministic — regenerate from the
  same catalogue to reproduce; bump `version` if the schema changes.
- **Registry drift:** `openneuro_meg.yaml` is checked in; refresh via
  `scripts/update-openneuro-registry.sh` and commit the diff to make
  corpus changes reviewable.
