# 07 — UI/UX Design

Operator-facing surfaces only — there is no end-user application UI.

## Landing page (`packages/landing`)

Single-page Next.js static export deployed to GitHub Pages under the
repo basePath.

- **Hero** — pipeline value proposition + terminal-style mockup of the
  catalog/preprocess commands.
- **Pipeline section** — the five numbered stages (catalog → production
  preprocess → targeted preprocess → shard preprocess → train)
  mirroring `scripts/pipeline/01–05`.
- **Features / CTA** — links to the GitHub repo, Actions, and the
  `packages/libs/model` inference package README.
- Shared molecules (`Navbar`, `Hero`, `Terminal`, `Features`, `CTA`,
  `Footer`, `SectionHead`) follow the convention used across
  `hieudoanm/*/packages/landing` repos; content arrives via props.
- Monochrome DaisyUI theme (black/white, red reserved for errors);
  static assets published from `assets/` where present.

## Workflow UX

- Dispatch wrappers accept `key=value` inputs and `--watch`/`--dry-run`;
  `--dry-run` prints the exact `gh workflow run` command for review
  before triggering real runs. `make run N DRY_RUN=1` does the same.
- Smoke vs production is an explicit `mode` input — hosted smoke jobs
  are cheap and safe; production jobs require self-hosted runners and
  secrets.
- `make run 1..5` is the canonical local entry point; `EXTRA_INPUTS`
  forwards arbitrary workflow inputs.

## CLI UX

- `--verbose` for debug logging; commands print compact JSON summaries
  to stdout for scripting; errors go to stderr with non-zero exit.
- `--dry-run` on `production-preprocess` renders the plan without
  running downloads or preprocessing.
