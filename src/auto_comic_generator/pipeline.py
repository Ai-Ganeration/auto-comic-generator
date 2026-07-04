"""Thin orchestration CLI for the modular comic compiler."""

from __future__ import annotations

import argparse
from pathlib import Path
import shutil
import sys

from .audit import audit_build
from .assets import create_asset_inventory
from .dashboard import write_dashboard_html
from .export_epub import export_epub
from .export_manifest import create_export_manifest
from .export_pdf import export_pdf
from .lettering import create_lettering_plan
from .planning import create_layout_plan
from .render import render_book
from .render_manifest import create_render_manifest
from .reporting import write_build_report
from .review import write_review_html
from .schema import load_book
from .serialize import write_json
from .stage_catalog import create_stage_catalog
from .validate import validate_book
from .verify import verify_package


def _reset_generated_dir(path: Path) -> None:
    if path.exists():
        shutil.rmtree(path)
    path.mkdir(parents=True, exist_ok=True)


def build_comic(input_path: Path, out_dir: Path) -> dict[str, Path | list[Path]]:
    base_dir = input_path.parent
    book = load_book(input_path)
    report = validate_book(book, base_dir)
    stages_dir = out_dir / "stages"
    pages_dir = out_dir / "pages"
    _reset_generated_dir(stages_dir)
    _reset_generated_dir(pages_dir)
    stage_catalog = create_stage_catalog()
    pipeline_manifest_path = write_json(
        stages_dir / "00-pipeline-manifest.json",
        stage_catalog,
    )
    normalized_path = write_json(stages_dir / "01-normalized-comic.json", book)
    validation_path = write_json(
        stages_dir / "02-validation-report.json",
        {"ok": report.ok, "errors": report.errors, "warnings": report.warnings},
    )
    if report.errors:
        formatted = "\n".join(f"- {error}" for error in report.errors)
        raise ValueError(f"Comic validation failed:\n{formatted}")

    asset_inventory = create_asset_inventory(book, base_dir)
    asset_inventory_path = write_json(stages_dir / "03-asset-inventory.json", asset_inventory)
    layout_plan = create_layout_plan(book)
    layout_plan_path = write_json(stages_dir / "04-layout-plan.json", layout_plan)
    lettering_plan = create_lettering_plan(book)
    lettering_plan_path = write_json(stages_dir / "05-lettering-plan.json", lettering_plan)

    page_paths = render_book(book, pages_dir, base_dir, lettering_plan)
    render_manifest = create_render_manifest(book, page_paths)
    render_manifest_path = write_json(stages_dir / "06-render-manifest.json", render_manifest)
    pdf_path = export_pdf(page_paths, out_dir / "book.pdf")
    epub_path = export_epub(page_paths, out_dir / "book.epub", book.title)
    export_manifest = create_export_manifest(
        page_paths=page_paths,
        pdf_path=pdf_path,
        epub_path=epub_path,
    )
    export_manifest_path = write_json(stages_dir / "07-export-manifest.json", export_manifest)
    review_path = write_review_html(page_paths, out_dir / "review.html", book.title)
    report_path = out_dir / "build-report.json"
    verification_path = stages_dir / "08-package-verification.json"
    dashboard_path = write_dashboard_html(
        out_dir / "index.html",
        title=book.title,
        page_count=len(book.pages),
        validation_ok=report.ok,
        stage_definitions=stage_catalog.stages,
        stage_artifacts=[
            ("pipeline manifest", pipeline_manifest_path),
            ("normalized comic", normalized_path),
            ("validation report", validation_path),
            ("asset inventory", asset_inventory_path),
            ("layout plan", layout_plan_path),
            ("lettering plan", lettering_plan_path),
            ("render manifest", render_manifest_path),
            ("export manifest", export_manifest_path),
            ("package verification", verification_path),
        ],
        page_paths=page_paths,
        pdf_path=pdf_path,
        epub_path=epub_path,
        review_path=review_path,
        build_report_path=report_path,
    )
    verification_report = verify_package(
        book=book,
        page_paths=page_paths,
        pdf_path=pdf_path,
        epub_path=epub_path,
        review_path=review_path,
        dashboard_path=dashboard_path,
    )
    verification_path = write_json(verification_path, verification_report)
    if not verification_report.ok:
        formatted = "\n".join(f"- {error}" for error in verification_report.errors)
        raise ValueError(f"Package verification failed:\n{formatted}")

    report_path = write_build_report(
        report_path,
        book=book,
        validation=report,
        page_paths=page_paths,
        pdf_path=pdf_path,
        epub_path=epub_path,
        review_path=review_path,
        dashboard_path=dashboard_path,
        pipeline_manifest_path=pipeline_manifest_path,
        normalized_path=normalized_path,
        validation_path=validation_path,
        asset_inventory_path=asset_inventory_path,
        layout_plan_path=layout_plan_path,
        lettering_plan_path=lettering_plan_path,
        render_manifest_path=render_manifest_path,
        export_manifest_path=export_manifest_path,
        verification_path=verification_path,
        verification_ok=verification_report.ok,
    )

    return {
        "pages": page_paths,
        "pdf": pdf_path,
        "epub": epub_path,
        "review": review_path,
        "report": report_path,
        "dashboard": dashboard_path,
        "pipeline_manifest": pipeline_manifest_path,
        "normalized": normalized_path,
        "validation": validation_path,
        "asset_inventory": asset_inventory_path,
        "layout_plan": layout_plan_path,
        "lettering_plan": lettering_plan_path,
        "render_manifest": render_manifest_path,
        "export_manifest": export_manifest_path,
        "verification": verification_path,
    }


def inspect_comic(input_path: Path) -> dict:
    base_dir = input_path.parent
    book = load_book(input_path)
    report = validate_book(book, base_dir)
    asset_inventory = create_asset_inventory(book, base_dir) if not report.errors else None
    layout_plan = create_layout_plan(book) if not report.errors else None
    lettering_plan = create_lettering_plan(book) if not report.errors else None

    summary = {
        "title": book.title,
        "page_size": f"{book.width}x{book.height}",
        "page_count": len(book.pages),
        "validation": {
            "ok": report.ok,
            "errors": report.errors,
            "warnings": report.warnings,
        },
        "pages": [
            {
                "number": page.number,
                "layout": page.layout,
                "panels": len(page.panels),
            }
            for page in book.pages
        ],
    }
    if layout_plan is not None:
        summary["layouts"] = [
            {
                "page": page.number,
                "layout": page.layout,
                "purpose": page.purpose,
                "panel_count": page.panel_count,
            }
            for page in layout_plan.pages
        ]
    if lettering_plan is not None:
        summary["lettering_boxes"] = len(lettering_plan.boxes)
    if asset_inventory is not None:
        summary["assets"] = {
            "total": len(asset_inventory.items),
            "images": sum(1 for item in asset_inventory.items if item.kind == "image"),
            "color_fills": sum(1 for item in asset_inventory.items if item.kind == "color"),
        }
    return summary


def _print_inspection(summary: dict) -> None:
    print(f"Title: {summary['title']}")
    print(f"Page size: {summary['page_size']}")
    print(f"Pages: {summary['page_count']}")
    validation = summary["validation"]
    print(f"Validation: {'passed' if validation['ok'] else 'failed'}")
    for error in validation["errors"]:
        print(f"  error: {error}")
    for warning in validation["warnings"]:
        print(f"  warning: {warning}")
    for page in summary.get("layouts", summary["pages"]):
        purpose = f" - {page['purpose']}" if "purpose" in page else ""
        print(
            f"Page {page['page'] if 'page' in page else page['number']}: "
            f"{page['layout']} ({page['panel_count'] if 'panel_count' in page else page['panels']} panels){purpose}"
        )
    if "lettering_boxes" in summary:
        print(f"Lettering boxes: {summary['lettering_boxes']}")
    if "assets" in summary:
        assets = summary["assets"]
        print(
            f"Assets: {assets['total']} total "
            f"({assets['images']} image, {assets['color_fills']} color fills)"
        )


def _print_audit(audit) -> None:
    print(f"Title: {audit.title}")
    print(f"Pages expected: {audit.page_count}")
    print(f"Audit: {'passed' if audit.ok else 'failed'}")
    print(f"Input validation: {'passed' if audit.validation_ok else 'failed'}")
    print(f"Package verification: {'passed' if audit.package.ok else 'failed'}")
    missing_count = len(audit.missing_stage_files)
    print(f"Stage files: {len(audit.stage_files) - missing_count}/{len(audit.stage_files)} present")
    for path in audit.missing_stage_files:
        print(f"  missing: {path}")
    for error in audit.package.errors:
        print(f"  package error: {error}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Build or inspect a comic package from comic.json.")
    subparsers = parser.add_subparsers(dest="command")

    build_parser = subparsers.add_parser("build", help="Build PNG, PDF, EPUB, review, and report outputs.")
    build_parser.add_argument("input", type=Path, help="Path to comic JSON.")
    build_parser.add_argument("--out", type=Path, default=Path("outputs/demo"), help="Output directory.")

    inspect_parser = subparsers.add_parser("inspect", help="Print a high-level manifest/layout summary.")
    inspect_parser.add_argument("input", type=Path, help="Path to comic JSON.")

    audit_parser = subparsers.add_parser("audit", help="Audit an existing build output without rebuilding.")
    audit_parser.add_argument("input", type=Path, help="Path to comic JSON.")
    audit_parser.add_argument("--out", type=Path, default=Path("outputs/demo"), help="Output directory to audit.")

    argv = sys.argv[1:]
    if argv and argv[0] not in {"build", "inspect", "audit", "-h", "--help"}:
        argv = ["build", *argv]
    args = parser.parse_args(argv)

    if args.command == "inspect":
        _print_inspection(inspect_comic(args.input))
        return

    if args.command == "audit":
        _print_audit(audit_build(args.input, args.out))
        return

    if args.command is None:
        parser.error("command is required")

    result = build_comic(args.input, args.out)
    print(f"Rendered {len(result['pages'])} page(s)")
    print(f"PDF: {result['pdf']}")
    print(f"EPUB: {result['epub']}")
    print(f"Review: {result['review']}")
    print(f"Report: {result['report']}")
    print(f"Dashboard: {result['dashboard']}")


if __name__ == "__main__":
    main()
