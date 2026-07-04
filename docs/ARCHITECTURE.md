# Architecture

This project is intentionally organized as a small compiler pipeline. Each
module owns one decision layer.

## Layers

| Layer | File | Owns |
|---|---|---|
| Schema | `schema.py` | The comic data contract |
| Stage Catalog | `stage_catalog.py` | Human-readable stage ownership map |
| Assets | `assets.py` | Image/color asset inventory |
| Layouts | `layouts.py` | Named panel rectangles and layout intent |
| Validation | `validate.py` | Preflight checks before expensive work |
| Lettering | `lettering.py` | Caption and dialogue box placement |
| Rendering | `render.py` | Comic pages to full-page PNG images |
| PDF export | `export_pdf.py` | Page images to PDF |
| EPUB export | `export_epub.py` | Page images to fixed-layout EPUB |
| Review | `review.py` | Human-readable flipbook |
| Dashboard | `dashboard.py` | Human-facing build index |
| Planning | `planning.py` | Inspectable page and panel layout plan |
| Reporting | `reporting.py` | Inspectable build summary |
| Verification | `verify.py` | Post-build artifact/package checks |
| Audit | `audit.py` | Existing-build inspection without rebuilding |
| Pipeline | `pipeline.py` | Orchestration only |

## Boundary Rule

The renderer does not know about EPUB internals. The EPUB exporter does not know
about panel layouts. The pipeline wires modules together but should not contain
business logic.

That separation is the main product bet: a human should be able to inspect the
process at a high level and understand what happened stage by stage.

## Current Product Slice

Input:

```text
samples/comic.json
```

Outputs:

```text
outputs/demo/pages/page-001.png
outputs/demo/stages/00-pipeline-manifest.json
outputs/demo/stages/01-normalized-comic.json
outputs/demo/stages/02-validation-report.json
outputs/demo/stages/03-asset-inventory.json
outputs/demo/stages/04-layout-plan.json
outputs/demo/stages/05-lettering-plan.json
outputs/demo/stages/06-render-manifest.json
outputs/demo/stages/07-export-manifest.json
outputs/demo/stages/08-package-verification.json
outputs/demo/book.pdf
outputs/demo/book.epub
outputs/demo/review.html
outputs/demo/index.html
outputs/demo/build-report.json
```

## Human Inspection Points

Before opening the final EPUB, a person can inspect:

- `00-pipeline-manifest.json` — stage names, owning modules, and expected artifacts.
- `01-normalized-comic.json` — what the compiler believes the input means.
- `02-validation-report.json` — errors and warnings before expensive work.
- `03-asset-inventory.json` — external images and color-fill panel assets.
- `04-layout-plan.json` — page layouts, panel rectangles, text/image presence.
- `05-lettering-plan.json` — caption/dialogue boxes and styles.
- `06-render-manifest.json` — source page to rendered PNG mapping.
- `07-export-manifest.json` — rendered page inputs to PDF/EPUB outputs.
- `08-package-verification.json` — generated file checks, page dimensions, EPUB entries.
- `build-report.json` — stage-by-stage outputs.
- `index.html` — a human-facing dashboard linking all outputs and stage artifacts.

The dashboard also renders the stage manifest inline as a responsibility table,
so a reviewer can see which module owns each stage without opening source files.

These files are intentionally stable JSON, not logs.

## Commands

```bash
PYTHONPATH=src python3 -m auto_comic_generator.pipeline inspect samples/comic.json
PYTHONPATH=src python3 -m auto_comic_generator.pipeline build samples/comic.json --out outputs/demo
PYTHONPATH=src python3 -m auto_comic_generator.pipeline audit samples/comic.json --out outputs/demo
```

## Next Architectural Additions

1. Add an `authoring/` layer that turns premises or scripts into `comic.json`.
2. Add an `assets/` layer that tracks generated panel art separately from page rendering.
3. Add a richer balloon placement module instead of keeping placement inside `render.py`.
4. Add EPUB validation and image optimization as explicit pipeline stages.
