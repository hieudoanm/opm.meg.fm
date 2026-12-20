# AGENTS.md — opm.meg.fm

OPM-MEG foundation model: one repo containing the OpenNeuro training
pipeline (`packages/pipelines/opm.meg`, dist `opm-meg-ai`) and the model +
inference package (`packages/libs/model`, dist `opm-meg-model`), plus the
static-export landing site (`packages/landing`).

## Structure

- `packages/pipelines/opm.meg/` — `opm-meg-ai` uv project: orchestration package
  `src/opm_meg_ai` (OpenNeuro client/catalog/registry + pipeline stages +
  CLI) plus the five domain packages
  `opm-meg-ai-{fetch,set,train,bench,report}`, `configs/`, `tests/`,
  `pyproject.toml` + `uv.lock`. Python `>=3.12`.
- `packages/libs/model/` — `opm-meg-model` uv project (src layout):
  `inference/` (load checkpoints, encode preprocessed runs → embeddings),
  `models/` (encoder-only transformer + decoder for pretraining),
  `tokenizers/` (geometry-aware OPM-MEG/eeg/fmri/fnirs/ieeg/meg
  tokenizers), `adapters/` (Universal Brain Extensions platform
  contract), `tests/`. Python `>=3.12`.
- `packages/landing/` — `@opm.meg.fm/landing`, Next.js 16 static-export
  site → GitHub Pages (`/opm.meg.fm` basePath in production).
- `docs/` — normative product spec `00`–`12` + `research/` notes +
  `references/` paper artefacts.
- `research/` — manuscript draft, figures, tables.
- `examples/` — researcher-facing usage scripts.
- `scripts/` — `trigger-workflow.sh`, `pipeline/01–05` dispatch wrappers,
  registry helpers, `ci.sh`.
- `assets/` — canonical branding SVGs + generated PNGs + conversion/sync
  scripts (see `assets/AGENTS.md`); `packages/landing/public/` is
  generated output, not hand-edited.
- `.github/workflows/` — `ci.yml` (ruff + pytest + model sdist release),
  `ci-landing.yaml`, and the five OpenNeuro pipeline workflows `01`–`05`.

## Commands

```bash
pnpm install                 # workspace root — installs @opm.meg.fm/landing deps

cd packages/pipelines/opm.meg
uv sync --locked
uv run --no-sync pytest -q
uv run --no-sync ruff check src tests && uv run --no-sync ruff format --check src tests

cd packages/libs/model
uv sync
uv run pytest -q
uv build --sdist             # dist/opm_meg_model-*.tar.gz — the release artifact

cd ../..
make run 1..5                # dispatch numbered pipeline workflows (DRY_RUN=1, WATCH=1)
```

## Conventions

- Two independent uv projects (`packages/pipelines/opm.meg`, `packages/libs/model`);
  run all `uv` commands with `--project <dir>` or from that directory.
  Do not download MEG datasets or run training pipelines locally —
  metadata-only catalogue smoke tests are acceptable.
- pnpm 12 + Node 26 workspace; the only JS package is
  `packages/landing` (`@opm.meg.fm/landing`).
- Python import names stay `opm_meg_ai*` (pipeline) and `opm_meg_model`
  (model); dist names `opm-meg-ai` / `opm-meg-model`.
- Ruff `line-length 100`, `target-version py312`, rules
  `E,F,I,W,B,UP,C4,SIM`.
- Git hooks (when installed): `.husky/pre-commit` runs lint-staged
  (ruff on `*.py` for both projects, prettier on docs/config),
  `.husky/commit-msg` runs commitlint (Conventional Commits).
- The root `Makefile` dispatches the numbered OpenNeuro pipeline
  workflows; use `DRY_RUN=1` when validating changes.
- Production data paths belong on self-hosted GitHub Actions runners
  labeled `self-hosted,linux,x64,large-storage` (plus `gpu` for
  training).
- The primary branch is `master`.

## Validation

```bash
uv run --no-sync --project packages/pipelines/opm.meg pytest packages/pipelines/opm.meg/tests -q
uv run --no-sync --project packages/libs/model pytest packages/libs/model/tests -q
actionlint .github/workflows/*.yml
pnpm run lint && pnpm run typecheck && pnpm run test && pnpm run build   # landing
```
