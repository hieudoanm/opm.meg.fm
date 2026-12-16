# assets/

Branding sources and generated raster assets for opm.meg.fm.

## Layout

```text
assets/
├── branding/
│   ├── svg/    # canonical SVG sources (logo, favicon, square, og)
│   └── png/    # rendered PNGs — generated, do not edit by hand
├── svg-to-png.sh    # every */svg/*.svg -> sibling */png/*.png (rsvg-convert)
└── sync-assets.sh   # branding SVGs -> packages/landing/public (+ og.png, favicon.ico)
```

## Brand mark

The logo/favicon glyph is a **horseshoe magnet** — the OPM-MEG mark. When the
mark changes, source the glyph from a **`react-icons/pi` (Phosphor) icon SVG**
— currently `PiMagnet` — not a hand-drawn path. Keep the monochrome scheme — white `#FFFFFF` rounded-square +
`#171717` stroke for icons, neutral dark ramp + `#F5F5F5` text for
previews (see the `opm-light`/`opm-dark` DaisyUI themes in `packages/landing/src/app/globals.css`);
regenerate PNGs afterwards.

## Regenerate

```bash
assets/svg-to-png.sh     # needs librsvg (brew install librsvg)
assets/sync-assets.sh    # needs rsvg-convert + ImageMagick for favicon.ico
```

`sync-assets.sh` copies `logo.svg`/`favicon.svg` into `packages/landing/public/`,
renders `og.png` at 1200×630, and builds `favicon.ico` (16/32/48/256) with
`magick`. It is a no-op when `packages/landing/public` does not exist.
