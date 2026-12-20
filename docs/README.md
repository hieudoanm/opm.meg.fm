# opm.meg.fm — Product Specification

Product strategy · Functional requirements · Architecture · Data model ·
Delivery roadmap

> This document is the product-strategy source. The normative implementation
> set is [`00`–`12`](#normative-documents). Where this document and the
> numbered documents disagree on implementation detail, the numbered
> documents govern. Per-topic research and design notes live in
> [`research/`](research/); reference artefacts for external papers live in
> [`references/`](references/).

## Normative documents

| #   | Document                                                 | Governs                                                              |
| --- | -------------------------------------------------------- | -------------------------------------------------------------------- |
| 00  | [`00-overview.md`](00-overview.md)                       | Product vision and scope                                             |
| 01  | [`01-requirements.md`](01-requirements.md)               | Functional/non-functional requirements                               |
| 02  | [`02-features.md`](02-features.md)                       | User-visible behaviour                                               |
| 03  | [`03-user-stories.md`](03-user-stories.md)               | User goals and acceptance scenarios                                  |
| 04  | [`04-architecture.md`](04-architecture.md)               | Package layout, pipeline stages, GitHub Actions orchestration        |
| 05  | [`05-data-model.md`](05-data-model.md)                   | Catalog YAML/JSONL, registry, shard plan, `signals.zarr`/`meta.json` |
| 06  | [`06-api-specification.md`](06-api-specification.md)     | `opm-meg-ai` CLI, workflow dispatch inputs, `scripts/` wrappers      |
| 07  | [`07-ui-ux-design.md`](07-ui-ux-design.md)               | Landing page and operator-facing surfaces                            |
| 08  | [`08-tech-stack.md`](08-tech-stack.md)                   | Allowed technologies and dependency policy                           |
| 09  | [`09-testing-strategy.md`](09-testing-strategy.md)       | Test layers, fixtures, acceptance criteria                           |
| 10  | [`10-implementation-plan.md`](10-implementation-plan.md) | Phased delivery plan                                                 |
| 11  | [`11-deployment.md`](11-deployment.md)                   | CI, self-hosted runners, GitHub Pages                                |
| 12  | [`12-operations.md`](12-operations.md)                   | Operations: artifacts, object storage, secrets, security             |

---

## 1. Product vision

`opm.meg.fm` is the data and training infrastructure for an OPM-first
brain foundation model built from public MEG. It inventories the
OpenNeuro MEG corpus, selects datasets with raw recordings, preprocesses
them into Zarr tensor runs on self-hosted GitHub Actions runners, and
trains masked-reconstruction foundation models with the in-repo
`opm_meg_ai_train` package. The released model package
(`opm_meg_model` inference + models) lives in `packages/libs/model`.

## 2. Target users

| Persona     | Primary need                                 | Desired outcome                           |
| ----------- | -------------------------------------------- | ----------------------------------------- |
| ML engineer | Preprocessed OPM-MEG tensor runs             | `production-preprocess` / shard workflows |
| Researcher  | Know which OpenNeuro MEG datasets are usable | `catalog` + `summarize` + registry YAML   |
| Ops         | Run corpus-scale preprocessing reliably      | self-hosted runner matrix + S3 sync       |
| Visitor     | Understand the pipeline                      | `packages/landing` site                   |

## 3. Scope and priorities

- **P0** — OpenNeuro MEG cataloguing, BIDS-MEG file classification,
  dataset registry, shard planning, deterministic downloads,
  MNE-based preprocessing (`opm_meg_ai_set`), smoke/production training.
- **P1** — corpus-scale production preprocessing workflow, tensor runs →
  object storage, foundation-model training dispatch.
- **Out of scope** — model release packaging (lives in `opm.meg.fm`),
  clinical validation, dataset derivative redistribution, non-OpenNeuro
  sources (historical Mendeley/UCL/Video-MEG pipelines removed).

## 4. Functional requirements

See [`01-requirements.md`](01-requirements.md).

## 5. User journeys

### Journey A — Smoke-test the pipeline

1. `scripts/pipeline/01-openneuro-meg-catalog.sh max_datasets=20 --watch`
2. `scripts/pipeline/04-preprocess-meg.sh mode=smoke dataset_ids=ds005107 --watch`
3. `scripts/pipeline/05-train-foundation.sh mode=smoke --watch`

### Journey B — Corpus-scale production run

1. `01-openneuro-meg-catalog` (weekly schedule or manual) → catalog
   artifact + shard plan.
2. `02-openneuro-production` for full-snapshot download → preprocess per
   dataset on self-hosted runners.
3. `04-preprocess-meg` for shard-level download → preprocess.
4. Tensor runs synchronize to `DATA_BUCKET_URI` object storage.
5. `05-train-foundation` production mode builds a data config from the
   tensor root and trains on GPU runners.

## 6. Application surface

| Surface              | Purpose                                                                                                                 |
| -------------------- | ----------------------------------------------------------------------------------------------------------------------- |
| `packages/pipelines/opm.meg`  | `opm-meg-ai` uv project: `opm_meg_ai` orchestration + `opm_meg_ai_{fetch,set,train,bench,report}` domain packages + CLI |
| `packages/landing`   | Next.js static-export site → GitHub Pages                                                                               |
| `scripts/`           | `trigger-workflow.sh`, `pipeline/01–05` dispatch wrappers, registry helpers, `ci.sh`                                    |
| `docs/research/`     | Per-topic research/design notes (model, tokenizer, datasets, Meta audit)                                                |
| `docs/references/`   | Reference artefacts (e.g. Universal Brain Model paper)                                                                  |
| `.github/workflows/` | CI + five pipeline workflows + landing CI                                                                               |

## 7. Technical architecture

See [`04-architecture.md`](04-architecture.md).

## 8. Current implementation status

Full CLI surface implemented (13 subcommands), OpenNeuro MEG catalog and
registry, file-kind classification, shard planner, resumable downloader,
MNE preprocessing orchestration, production orchestrator, data-config
generator, smoke-recording generator, torchrun command renderer, six
workflows, dispatch wrappers, and landing site. No released tensor corpus
yet — production runs are operator-triggered.

## 9. Non-functional requirements

See [`01-requirements.md`](01-requirements.md).

## 10. Design and UX

See [`07-ui-ux-design.md`](07-ui-ux-design.md).

## 11. Testing strategy

See [`09-testing-strategy.md`](09-testing-strategy.md).

## 12. Deployment

See [`11-deployment.md`](11-deployment.md) and [`12-operations.md`](12-operations.md).

## 13. Contributing

See [`AGENTS.md`](../AGENTS.md), `CONTRIBUTING.md`, and
`packages/pipelines/opm.meg/AGENTS.md`-style conventions in each package.

## 14. License

See [LICENSE](../LICENSE) (MIT).
