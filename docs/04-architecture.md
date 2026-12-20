# 04 — Architecture

Package layout, pipeline stages, and GitHub Actions orchestration.
Normative source: `packages/pipelines/opm.meg/src/opm_meg_ai/` plus the five
domain packages under `packages/pipelines/opm.meg/`.

## Package map

```
opm.meg.fm/
├── packages/
│   ├── pipeline/                  # single uv project, dist "opm-meg-ai"
│   │   ├── src/opm_meg_ai/        # orchestration package
│   │   │   ├── cli.py             # argparse surface (13 subcommands)
│   │   │   ├── openneuro/
│   │   │   │   ├── client.py      # GraphQL client (stdlib only)
│   │   │   │   ├── files.py       # BIDS-MEG file-kind classification
│   │   │   │   ├── catalog.py     # records, inventory, selection, summary
│   │   │   │   └── registry.py    # dataset registry YAML read/write
│   │   │   └── pipeline/
│   │   │       ├── download.py    # resumable parallel downloader
│   │   │       ├── shards.py      # shard plan build/read/write
│   │   │       ├── preprocess.py  # delegates to opm_meg_ai_set
│   │   │       ├── production.py  # per-dataset orchestration
│   │   │       ├── training.py    # torchrun command rendering
│   │   │       └── smoke.py       # synthetic recording generator
│   │   ├── opm-meg-ai-fetch/      # dataset fetch helpers
│   │   ├── opm-meg-ai-set/        # MNE preprocessing → signals.zarr
│   │   ├── opm-meg-ai-train/      # models, objectives, pretrain loop
│   │   ├── opm-meg-ai-bench/      # benchmark harness
│   │   ├── opm-meg-ai-report/     # reporting utilities
│   │   ├── tests/                 # metadata/synthetic pytest suite
│   │   └── configs/               # catalog registry, preprocess,
│   │                              #   training presets
│   └── landing/                   # Next.js static export → Pages
├── scripts/
│   ├── trigger-workflow.sh        # gh workflow-run wrapper
│   ├── openneuro-dataset-ids.sh   # list MEG dataset IDs
│   ├── update-openneuro-registry.sh
│   ├── ci.sh                      # → ci.yml
│   └── pipeline/01–05-*.sh        # stage wrappers in execution order
├── docs/                          # this spec + research/ + references/
├── Makefile                       # make run 1..5, lint, test, verify
└── .github/workflows/             # ci + 5 pipeline workflows + landing CI
```

## Data flow

```
OpenNeuro GraphQL                self-hosted runners                    object storage
        │                              │                                    │
        ▼                              ▼                                    ▼
registry/catalog ──► shards.json ──► download ──► opm_meg_ai_set ──► signals.zarr ──► aws s3 sync
        │              │                    │            + meta.json                │
        │              └── select-production-datasets                                ▼
        └── summarize / inspect-dataset                                  build-data-config →
                                                                          opm_meg_ai_train.pretrain
```

## Key decisions

- **Single uv project, six packages:** the orchestrator
  (`opm_meg_ai`) and the domain packages (`opm_meg_ai_{fetch,set,
train,bench,report}`) ship in one `opm-meg-ai` distribution so the
  whole pipeline shares one locked environment; the sdist includes all
  six via hatch wheel `packages`.
- **Stdlib GraphQL client:** `openneuro/client.py` uses `urllib` only —
  cataloguing needs no heavy deps; `mne`/`torch`/`zarr` are project
  dependencies because every downstream stage needs them.
- **BIDS-MEG classification is regex-based:** `files.py` maps paths to
  `raw_meg | preproc_meg | emptyroom_meg` recordings and
  `meg_channels | meg_events | meg_coordsystem | meg_scans |
meg_metadata` sidecars, extracting subject/session/task/run entities.
  CTF `.ds` directories group as one recording.
- **Registry is checked in and OPM-only:**
  `configs/catalog/openneuro_meg.yaml` pins the `likely_opm` dataset set
  so production runs are reproducible and scoped to OPM-MEG; workflows
  can override via `dataset_ids` dispatch inputs.
- **Preprocessing is delegated, not reimplemented:**
  `pipeline/preprocess.py` calls `opm_meg_ai_set.run_pipeline` (MNE
  ingest → QC → denoise options → filter/notch/resample → Zarr) and
  only handles shard bookkeeping and BIDS-mirrored output layout.
- **Tensor contract:** each run directory holds `signals.zarr`
  (`data` float32 `(C, T)`, chunked, `sfreq` attr) + `meta.json`
  (channels, windows bookkeeping, QC, provenance, config echo) — this
  is the interface `opm_meg_ai_train`'s data pipeline consumes.
- **Workflows are the orchestration layer:** the CLI is deliberately
  single-machine; matrixing, artifacts, secrets, and storage sync live
  in GitHub Actions YAML, not Python.

## Interfaces

- `python -m opm_meg_ai` / `opm-meg-ai` console entry.
- OpenNeuro GraphQL endpoint `https://openneuro.org/crn/graphql`
  (overridable via `--endpoint`; optional Bearer `token` for private
  sets).
- GitHub Actions artifacts: `openneuro-meg-catalog`,
  `production-preprocess-plan`, `preprocess-shard-plan`,
  `smoke-meg-tensors`, `opm-meg-ai-smoke-run`.
- Object storage: `DATA_BUCKET_URI` (e.g. `s3://bucket/opm-meg-ai`),
  `AWS_*` secrets; production storage root `/mnt/opm-meg-fm`.
