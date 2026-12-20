# 09 — Testing Strategy

## Layers

| Layer             | Where                                                                                 | What                                                                                                                                                                                                  |
| ----------------- | ------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Unit (metadata)   | `packages/pipelines/opm.meg/tests/`                                                            | File-kind classification, catalog record building, registry read/write, OPM heuristics, shard determinism, preprocess orchestration, production planning, training command rendering, smoke recording |
| Smoke (hosted CI) | `ci.yml` `test` job                                                                   | `uv sync --locked` + `pytest` — seconds, no downloads                                                                                                                                                 |
| Pipeline smoke    | `04-preprocess-meg.yml mode=smoke`, `05-train-foundation.yml mode=smoke`              | One dataset shard / synthetic recording on `ubuntu-latest`                                                                                                                                            |
| E2E production    | `02-openneuro-production.yml`, `03-meg-targeted-preprocess.yml`, `04 mode=production` | Self-hosted runners; operator-triggered only                                                                                                                                                          |
| Landing           | `ci-landing.yaml`                                                                     | lint + typecheck + build for `packages/landing`                                                                                                                                                       |

## Fixtures and constraints

- GraphQL responses are faked — tests never hit OpenNeuro.
- `test_openneuro_{client,files,catalog,registry}.py` cover the
  classification rules (`raw_meg`/`preproc_meg`/`emptyroom_meg`,
  sidecars, CTF `.ds` container grouping) and selection predicates.
- `test_pipeline_preprocess.py` covers shard→recording mapping,
  empty-room skipping, and BIDS-mirrored output layout with stubbed
  preprocessing.
- `test_production.py` covers dataset selection, chunking, and
  skip-existing idempotency; `test_training.py` covers the torchrun
  command rendering.
- Smoke training (`make-smoke-recording` → `pretrain`) was verified
  end-to-end locally on CPU: xtiny model, synthetic recording, checkpoint
  written.

## Acceptance criteria

- `uv run --no-sync pytest -q` green inside `packages/pipelines/opm.meg`
  (128 tests at last full run).
- `uv run --no-sync ruff check packages/pipelines/opm.meg` and
  `ruff format --check packages/pipelines/opm.meg` clean.
- `actionlint .github/workflows/*.yml` clean.
- New pipeline behaviour ships with a metadata-level unit test where
  feasible; imaging-dependent paths get a `mode=smoke` workflow check.
