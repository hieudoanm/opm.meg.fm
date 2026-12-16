# Contributing

- Python ≥3.12, `uv sync --locked --project packages/pipeline` to install,
  `uv run --no-sync --project packages/pipeline pytest packages/pipeline/tests/` to test
  (pytest `pythonpath` covers `src/` and the `opm-meg-ai-*` subprojects automatically).
- For `python -m` CLIs outside pytest, run from `packages/pipeline` or set
  `PYTHONPATH=packages/pipeline/src:packages/pipeline/opm-meg-ai-fetch:packages/pipeline/opm-meg-ai-set:packages/pipeline/opm-meg-ai-train:packages/pipeline/opm-meg-ai-bench:packages/pipeline/opm-meg-ai-report`.
- The OpenNeuro pipeline CLI is `python -m opm_meg_ai` (see `--help`);
  dataset registry refresh: `scripts/update-openneuro-registry.sh`.
- Heavy experiments (dataset downloads, MEG preprocessing, training) run on
  GitHub Actions — see `.github/workflows/01..05`; keep local runs to unit tests.
- Honesty policy: never fabricate results; blocked experiments stay
  marked blocked; every published number must trace to an experiment log.
- Commits: concise message focused on why; no co-author trailers unless asked.
