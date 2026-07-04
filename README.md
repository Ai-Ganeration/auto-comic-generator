# Auto Comic Generator

A modular comic compiler for experimenting with auto-generated comics without
burying the process inside one coupled script.

The first product target is intentionally practical:

1. Read a structured `comic.json`.
2. Validate the book, pages, panels, text, and assets.
3. Render full-page comic PNGs.
4. Export a PDF.
5. Export a fixed-layout EPUB.
6. Generate a human-reviewable HTML flipbook.

The system is organized so a person can inspect each stage independently.

## Pipeline

```text
samples/comic.json
  -> validate
  -> render pages
  -> export PDF
  -> export EPUB
  -> write review.html
```

## Run

```bash
PYTHONPATH=src python3 -m auto_comic_generator.pipeline inspect samples/comic.json
PYTHONPATH=src python3 -m auto_comic_generator.pipeline build samples/comic.json --out outputs/demo
PYTHONPATH=src python3 -m auto_comic_generator.pipeline audit samples/comic.json --out outputs/demo
```

Outputs are written to `outputs/`, which is ignored by git.

The build also writes inspectable stage artifacts:

```text
outputs/demo/stages/00-pipeline-manifest.json
outputs/demo/stages/01-normalized-comic.json
outputs/demo/stages/02-validation-report.json
outputs/demo/stages/03-asset-inventory.json
outputs/demo/stages/04-layout-plan.json
outputs/demo/stages/05-lettering-plan.json
outputs/demo/stages/06-render-manifest.json
outputs/demo/stages/07-export-manifest.json
outputs/demo/stages/08-package-verification.json
outputs/demo/build-report.json
outputs/demo/index.html
```

Those files are the high-level audit trail for the process.

## Structure

```text
src/auto_comic_generator/
  schema.py       # Book/Page/Panel/TextBox data contract
  assets.py       # Asset inventory artifact
  stage_catalog.py # Human-readable stage ownership catalog
  layouts.py      # Named panel layout templates
  validate.py     # Preflight checks and warnings
  render.py       # Comic JSON -> full-page PNGs
  export_pdf.py   # PNG pages -> PDF
  export_epub.py  # PNG pages -> fixed-layout EPUB
  review.py       # Review flipbook HTML
  render_manifest.py # Source page to rendered image map
  export_manifest.py # Rendered page inputs to package outputs map
  planning.py     # Layout plan artifact
  lettering.py    # Caption/dialogue box placement artifact
  reporting.py    # Build report artifact
  audit.py        # Existing-build audit without rebuilding
  pipeline.py     # Thin orchestration CLI
```

The renderer is deliberately image-first: each finished comic page becomes a
single PNG, then PDF/EPUB packaging consumes those stable page images. That
keeps the EPUB reliable across readers and makes every stage inspectable.
