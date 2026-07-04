"""Build reports for human inspection of the pipeline."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .schema import Book
from .validate import ValidationReport


def write_build_report(
    out_path: Path,
    *,
    book: Book,
    validation: ValidationReport,
    page_paths: list[Path],
    pdf_path: Path,
    epub_path: Path,
    review_path: Path,
    dashboard_path: Path,
    pipeline_manifest_path: Path,
    normalized_path: Path,
    validation_path: Path,
    asset_inventory_path: Path,
    layout_plan_path: Path,
    lettering_plan_path: Path,
    render_manifest_path: Path,
    export_manifest_path: Path,
    verification_path: Path,
    verification_ok: bool,
) -> Path:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    payload: dict[str, Any] = {
        "title": book.title,
        "page_size": {"width": book.width, "height": book.height},
        "page_count": len(book.pages),
        "validation": {
            "ok": validation.ok,
            "errors": validation.errors,
            "warnings": validation.warnings,
        },
        "stages": [
            {
                "name": "pipeline_manifest",
                "status": "passed",
                "output": str(pipeline_manifest_path),
            },
            {
                "name": "normalize",
                "status": "passed",
                "output": str(normalized_path),
            },
            {
                "name": "validate",
                "status": "passed" if validation.ok else "failed",
                "errors": len(validation.errors),
                "warnings": len(validation.warnings),
                "output": str(validation_path),
            },
            {
                "name": "inventory_assets",
                "status": "passed",
                "output": str(asset_inventory_path),
            },
            {
                "name": "plan_layout",
                "status": "passed",
                "output": str(layout_plan_path),
            },
            {
                "name": "plan_lettering",
                "status": "passed",
                "output": str(lettering_plan_path),
            },
            {
                "name": "render",
                "status": "passed",
                "outputs": [str(path) for path in page_paths],
            },
            {
                "name": "render_manifest",
                "status": "passed",
                "output": str(render_manifest_path),
            },
            {
                "name": "export_pdf",
                "status": "passed",
                "output": str(pdf_path),
            },
            {
                "name": "export_epub",
                "status": "passed",
                "output": str(epub_path),
            },
            {
                "name": "export_manifest",
                "status": "passed",
                "output": str(export_manifest_path),
            },
            {
                "name": "review",
                "status": "passed",
                "output": str(review_path),
            },
            {
                "name": "dashboard",
                "status": "passed",
                "output": str(dashboard_path),
            },
            {
                "name": "verify_package",
                "status": "passed" if verification_ok else "failed",
                "output": str(verification_path),
            },
        ],
    }
    out_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return out_path
