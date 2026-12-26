# opm.meg.fm

OPM-MEG foundation model — one repository containing the full stack:

- **Training pipeline** (`packages/pipelines/opm.meg`, dist `opm-meg-ai`) —
  self-supervised pretraining on optically-pumped-magnetometer MEG.
  Training data comes **exclusively from OpenNeuro OPM-MEG datasets**:
  the pipeline catalogues public MEG datasets, selects OPM-MEG corpora
  (currently OPM-FACE/ds005107 — the only public OpenNeuro dataset
  flagged OPM), downloads BIDS snapshots, preprocesses recordings with
  MNE via `opm_meg_ai_set`, and pretrains the foundation model in
  `opm_meg_ai_train`.
- **Model + inference** (`packages/libs/model`, dist `opm-meg-model`) —
  standalone inference package: load checkpoints, encode preprocessed
  OPM-MEG recordings, extract embeddings. CPU and GPU. No training
  dependencies.

Adapted from Meta's Universal Brain architecture (audited in
`docs/research/META_*.md`), rebuilt for OPM sensor geometry and the
small public OPM-MEG data regime.

[![license](https://img.shields.io/badge/license-MIT-blue)](LICENSE)

## Screenshots

![opm.meg.fm landing — pipeline status, dataset registry, and model overview](packages/landing/screenshots/00-home.png)

## Status

Phases 00–13 complete: dataset registry → preprocessing → recording
schema → geometry-aware tokeniser → model → masked-reconstruction
pretraining → stimulus-conditioning machinery → multi-study pipeline →
benchmark suite → multimodal tokenisers → inference/release packaging →
manuscript draft. The OpenNeuro pipeline (catalog → production →
targeted → shards → train) mirrors `stroke.ai`. **130 tests passing.**
No trained release checkpoint yet — see `docs/research/RELEASE.md` for
blockers (data licence, stimulus media).

## Layout

```text
packages/
  pipeline/               # uv project (dist: opm-meg-ai)
    src/opm_meg_ai/       # OpenNeuro orchestration: openneuro/ + pipeline/ + cli
    opm-meg-ai-fetch/     # dataset registry, downloaders, validators
    opm-meg-ai-set/       # preprocessing→Zarr pipeline, tokenisers, recording schema
    opm-meg-ai-train/     # models, objectives, training, stimuli, inference, UBE adapter
    opm-meg-ai-bench/     # OPM NeuralBench evaluation suite
    opm-meg-ai-report/    # run QC + event alignment + HTML/JSON reports
    configs/              # catalog registry, preprocess + training configs
    tests/                # test suite
  python/                 # uv project (dist: opm-meg-model) — inference package
    src/opm_meg_model/    # inference/, models/, tokenizers/, adapters/
    tests/
  landing/                # marketing site (Next.js static export)
docs/                      # product spec 00-12 + research/ + references/
research/                  # manuscript draft, figures, tables, references
examples/                  # researcher-facing usage scripts
scripts/                   # trigger-workflow.sh, openneuro-dataset-ids.sh,
                            # update-openneuro-registry.sh, pipeline/01..05
```

`opm_meg_ai` is the pipeline CLI (`python -m opm_meg_ai`): `catalog`,
`update-registry`, `plan`, `download`, `preprocess`,
`production-preprocess`, `build-data-config`, `train-command`, …

## Inference quickstart

```bash
cd packages/libs/model
uv sync   # or: pip install torch numpy zarr
```

```python
from opm_meg_model import load_model

model = load_model("checkpoints/opm-xtiny.pt",
                   recording_meta=meta_json)
out = model.encode("path/to/preprocessed/run")
out.per_window   # (n_windows, d_model)
out.per_sensor   # (n_windows, n_channels, d_model)
out.per_token    # (n_tokens_total, d_model)
```

Input format: a preprocessed run directory (`meta.json` +
`signals.zarr`) produced by `opm_meg_ai_set`. Raw `.fif`/BIDS ingest is
intentionally out of scope for the inference package. Outputs are
embeddings — distributed representations, not interpretable brain maps.

## Pipelines

Numbered GitHub Actions workflows, dispatched via `make run N`:

| Step | Workflow                         | What it does                                                        |
| ---- | -------------------------------- | ------------------------------------------------------------------- |
| 1    | `01-openneuro-meg-catalog.yml`   | Scan OpenNeuro MEG datasets → JSONL catalog + shard plan            |
| 2    | `02-openneuro-production.yml`    | Self-hosted: full-BIDS download + `opm_meg_ai_set` per dataset      |
| 3    | `03-meg-targeted-preprocess.yml` | Targeted reruns (dataset/participant/config) on self-hosted runners |
| 4    | `04-preprocess-meg.yml`          | Download shard → preprocess recordings → `signals.zarr` tensors     |
| 5    | `05-train-foundation.yml`        | Smoke (synthetic CPU) or production torchrun pretraining            |

```bash
make run 1 DRY_RUN=1          # preview without dispatching
make run 1 WATCH=1            # dispatch + follow the run
scripts/update-openneuro-registry.sh   # refresh the dataset registry
```

## Quickstart

```bash
cd packages/pipelines/opm.meg
uv sync --locked
uv run --no-sync pytest -q
uv run --no-sync python -m opm_meg_ai --help

cd ../python
uv sync && uv run pytest -q
```

See `docs/` (normative spec `00`–`12`) and `docs/research/REPRODUCIBILITY.md`
for the full pipeline commands.

## Honesty policy

No fabricated results: blocked experiments are marked blocked, failed
experiments (denoise) are reported, and every published number traces to
an experiment log.
