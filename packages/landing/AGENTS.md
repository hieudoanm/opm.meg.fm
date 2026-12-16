# AGENTS.md — @opm.meg.fm/landing

Static-export Next.js site for `opm.meg.fm`, deployed to GitHub Pages under
the `/opm.meg.fm` basePath. Single page (`src/app/page.tsx`): hero +
editorial sections + `OperationsSection` (workflow badges + OPM dataset
registry) + `Features` + `CTA`.

## Structure

- `src/components/molecules/` — shared design-system components shared
  across `hieudoanm/*/packages/landing` repos (`Navbar`, `Hero`,
  `Terminal`, `Features`, `CTA`, `Footer`, `SectionHead`,
  `OperationsSection`); tests live in `__tests__/` next to each.
- `src/lib/seo.ts` — site constants (`SITE_URL`, `BASE_PATH`,
  `GITHUB_URL`, `JSON_LD`); `src/lib/pipeline-status.ts` — workflow badge
  and dataset-registry data.
- `src/app/{layout,page}.tsx`, `manifest.ts`, `robots.ts`, `sitemap.ts`.
- `public/` is generated output — edit `assets/` SVGs at the repo root and
  run `assets/svg-to-png.sh` + `assets/sync-assets.sh`.
- `e2e/screenshots.mjs` — headless-Chromium screenshot capture
  (`pnpm e2e:screenshots`, needs `pnpm build` first).

## Commands

```bash
pnpm install
pnpm lint && pnpm typecheck && pnpm test && pnpm build
pnpm format:check
```

## Conventions

- Monochrome DaisyUI theme (`opm-light` / `opm-dark`); red reserved for
  errors only.
- `output: "export"` — no server features; `basePath` is `/opm.meg.fm` in
  production only.
- Workflow badge/badges data must match `.github/workflows/` filenames.

<!-- BEGIN:nextjs-agent-rules -->

## This is NOT the Next.js you know

This version has breaking changes — APIs, conventions, and file structure may
all differ from your training data. Read the relevant guide in
`node_modules/next/dist/docs/` (resolved from this file's directory; in
monorepos the `next` package may not be visible from the repo root) before
writing any code. Heed deprecation notices.

This block is written and re-added by `next dev` — verify at
`node_modules/next/dist/server/lib/generate-agent-files.js`. Removing it from a
diff only re-creates the uncommitted change; committing it with your work keeps
the tree clean.

<!-- END:nextjs-agent-rules -->

<!-- BEGIN:nextjs-agent-upgrade -->

## Next.js upgrade reminders

Upgrade reminders emitted by this project's installed Next.js CLI during
`next dev` or `next build` are part of the `experimental.agentUpgrade` workflow.
Follow these reminders' instructions while respecting user instructions
declining upgrades.

<!-- END:nextjs-agent-upgrade -->
