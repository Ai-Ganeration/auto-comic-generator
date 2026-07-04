"""Pipeline stage catalog.

This is the human-readable process contract for the compiler. The pipeline
emits it as JSON so a reviewer can understand the build before opening code.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class StageDefinition:
    name: str
    owner: str
    description: str
    artifact: str | None


@dataclass(frozen=True)
class StageCatalog:
    stages: list[StageDefinition]


def create_stage_catalog() -> StageCatalog:
    return StageCatalog(
        stages=[
            StageDefinition(
                name="normalize",
                owner="schema.py",
                description="Load comic JSON into the compiler data contract.",
                artifact="01-normalized-comic.json",
            ),
            StageDefinition(
                name="validate",
                owner="validate.py",
                description="Check dimensions, page layout contracts, text limits, bubble styles, and asset paths.",
                artifact="02-validation-report.json",
            ),
            StageDefinition(
                name="inventory_assets",
                owner="assets.py",
                description="List image and color-fill panel assets with dimensions and file metadata.",
                artifact="03-asset-inventory.json",
            ),
            StageDefinition(
                name="plan_layout",
                owner="planning.py",
                description="Resolve pages and panels into normalized layout rectangles.",
                artifact="04-layout-plan.json",
            ),
            StageDefinition(
                name="plan_lettering",
                owner="lettering.py",
                description="Place captions and dialogue boxes before rendering.",
                artifact="05-lettering-plan.json",
            ),
            StageDefinition(
                name="render",
                owner="render.py",
                description="Render full-page PNG images from panels, assets, layouts, and lettering.",
                artifact="pages/page-*.png",
            ),
            StageDefinition(
                name="render_manifest",
                owner="render_manifest.py",
                description="Map source pages to rendered page image files.",
                artifact="06-render-manifest.json",
            ),
            StageDefinition(
                name="export_pdf",
                owner="export_pdf.py",
                description="Package rendered page images as a PDF.",
                artifact="book.pdf",
            ),
            StageDefinition(
                name="export_epub",
                owner="export_epub.py",
                description="Package rendered page images as a fixed-layout EPUB.",
                artifact="book.epub",
            ),
            StageDefinition(
                name="export_manifest",
                owner="export_manifest.py",
                description="Record rendered inputs and PDF/EPUB package outputs.",
                artifact="07-export-manifest.json",
            ),
            StageDefinition(
                name="review",
                owner="review.py",
                description="Create a page-by-page HTML flipbook for visual review.",
                artifact="review.html",
            ),
            StageDefinition(
                name="dashboard",
                owner="dashboard.py",
                description="Create the top-level human inspection page linking all artifacts.",
                artifact="index.html",
            ),
            StageDefinition(
                name="verify_package",
                owner="verify.py",
                description="Verify generated files, page dimensions, and EPUB structure.",
                artifact="08-package-verification.json",
            ),
        ]
    )
