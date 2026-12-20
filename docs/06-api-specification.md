# 06 — API Specification

Normative surface: `opm-meg-ai` CLI (`packages/pipelines/opm.meg/src/opm_meg_ai/cli.py`,
also `python -m opm_meg_ai`), workflow dispatch inputs, and `scripts/`
wrappers.

## Global flags

`--verbose`, `--endpoint` (default `https://openneuro.org/crn/graphql`),
`--timeout` (60 s). Optional Bearer token via client configuration for
private datasets.

## Subcommands

| Command                      | Key arguments                                                                                                                                             | Behaviour                                                               |
| ---------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------- |
| `catalog`                    | `--output`*, `--modality` (`MEG`), `--page-size` (25), `--max-datasets`, `--dataset-ids`, `--workers` (4), `--include-files/--no-include-files`           | Scan OpenNeuro → JSONL catalogue + `.summary.json`; prints summary      |
| `update-registry`            | `--output`*, `--modality` (`MEG`), `--page-size` (100), `--max-datasets`, `--dataset-ids`, `--workers` (8)                                                | Scan OpenNeuro → YAML dataset registry                                  |
| `inspect-dataset`            | `dataset_id`                                                                                                                                              | Print one full record incl. files                                       |
| `summarize`                  | `catalog`                                                                                                                                                 | Aggregate counts/bytes/errors/MEG inventory                             |
| `plan`                       | `catalog`, `--output`*, `--shard-gb` (25.0), `--prefer` (`preproc`\|`raw`), `--include-raw-fallback/--no-include-raw-fallback`, `--max-files-per-dataset`, `--opm-only/--no-opm-only` (default on) | Deterministic OPM-only shard plan JSON                                           |
| `download`                   | `shards`, `--shard-index`_, `--output-root`_, `--workers`                                                                                                 | Download one shard's entries (CI use)                                   |
| `preprocess`                 | `shards`, `--shard-index`_, `--input-root`_, `--output-dir`*, `--config`                                                                                  | Preprocess downloaded shard → `signals.zarr` runs                       |
| `select-production-datasets` | `catalog`, `--output`, `--max-datasets`, `--include-existing-preproc`, `--opm-only/--no-opm-only` (default on)                                            | Emit `{"dataset_count","dataset_ids"}` needing production preprocess (OPM-only by default)    |
| `tensorize-directory`        | `input_root`, `--output-dir`*, `--config`, `--participant-label`                                                                                          | Preprocess a local BIDS tree → tensor runs                              |
| `production-preprocess`      | `--dataset-ids`_, `--storage-root`_, `--config`, `--download-workers` (4), `--participant-label`, `--skip-existing`, `--dry-run`                          | Download → preprocess per dataset; exit 1 on any failure                |
| `build-data-config`          | `--tensor-root`_, `--output`_                                                                                                                             | Scan tensor root → training data YAML                                   |
| `make-smoke-recording`       | `--output`*, `--seconds` (48.0), `--seed` (0)                                                                                                             | Write synthetic `signals.zarr` + `meta.json` run                        |
| `train-command`              | `--config`_, `--data-config`, `--recording`, `--output-root`_, `--steps`, `--nproc-per-node` (1), extra args                                              | Print `torchrun --standalone … -m opm_meg_ai_train.training.pretrain …` |

`*` = required. `python -m opm_meg_ai` is equivalent to the console
script. Full BIDS snapshot downloads used by `production-preprocess`
are handled internally by `pipeline/download.py` +
`openneuro/client.py`, not exposed as a separate subcommand.

## Workflow dispatch surface

| Workflow                         | Trigger                               | Notable inputs                                                                                                                                          |
| -------------------------------- | ------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `ci.yml`                         | push `master`/PR                      | — (ruff + pytest, hosted)                                                                                                                               |
| `ci-landing.yaml`                | push (landing paths)/PR/dispatch      | lint, typecheck, build                                                                                                                                  |
| `01-openneuro-meg-catalog.yml`   | weekly cron (`23 4 * * 0`) + dispatch | `max_datasets`, `dataset_ids`, `workers`, `shard_gb`                                                                                                    |
| `02-openneuro-production.yml`    | dispatch                              | `catalog_run_id`, `dataset_ids`, `max_datasets`, `datasets_per_job`, `config`, `storage_root`, `download_workers`, `participant_label`, `skip_existing` |
| `03-meg-targeted-preprocess.yml` | dispatch                              | `dataset_ids`*, `participant_label`, `config`, `storage_root`, `download_workers`, `skip_existing`                                                      |
| `04-preprocess-meg.yml`          | dispatch                              | `mode` (`smoke`\|`production`), `dataset_ids`, `catalog_run_id`, `max_files_per_dataset`, `shard_gb`, `config`, `storage_root`                          |
| `05-train-foundation.yml`        | dispatch                              | `mode` (`smoke`\|`production`), `data_root`, `output_root`, `steps`, `nproc_per_node`, `config`                                                         |

## `scripts/` wrappers

```bash
scripts/ci.sh --watch
scripts/pipeline/01-openneuro-meg-catalog.sh max_datasets=20 --watch
scripts/pipeline/02-openneuro-production.sh dataset_ids=ds005107 max_datasets=1 --dry-run
scripts/pipeline/03-meg-targeted-preprocess.sh dataset_ids=ds005107 --dry-run
scripts/pipeline/04-preprocess-meg.sh mode=smoke dataset_ids=ds005107 --watch
scripts/pipeline/05-train-foundation.sh mode=smoke --watch
scripts/update-openneuro-registry.sh
```

All wrappers funnel through `trigger-workflow.sh`, which maps positional
`key=value` pairs to `gh workflow run -f` fields and supports `--repo`,
`--ref`, `--watch` (poll + `gh run watch --exit-status`), and `--dry-run`.
The root `Makefile` mirrors this: `make run 1` … `make run 5` with
`DRY_RUN=1`, `WATCH=1`, `EXTRA_INPUTS="key=value …"`. Defaults:
repo `hieudoanm/opm.meg.fm`, ref = current branch.
