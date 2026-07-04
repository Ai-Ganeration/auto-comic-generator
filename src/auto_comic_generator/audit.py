"""Audit an existing build directory without rebuilding it."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from .schema import load_book
from .stage_catalog import create_stage_catalog
from .validate import validate_book
from .verify import verify_package, VerificationReport


@dataclass(frozen=True)
class StageFileAudit:
    name: str
    path: str
    exists: bool


@dataclass(frozen=True)
class BuildAudit:
    ok: bool
    title: str
    page_count: int
    validation_ok: bool
    missing_stage_files: list[str]
    stage_files: list[StageFileAudit]
    package: VerificationReport


def _expected_stage_files(out_dir: Path) -> list[tuple[str, Path]]:
    stages_dir = out_dir / "stages"
    files = [("pipeline_manifest", stages_dir / "00-pipeline-manifest.json")]
    for stage in create_stage_catalog().stages:
        if stage.artifact and stage.artifact.endswith(".json"):
            files.append((stage.name, stages_dir / stage.artifact))
    return files


def audit_build(input_path: Path, out_dir: Path) -> BuildAudit:
    book = load_book(input_path)
    validation = validate_book(book, input_path.parent)
    page_paths = sorted((out_dir / "pages").glob("page-*.png"))
    package_report = verify_package(
        book=book,
        page_paths=page_paths,
        pdf_path=out_dir / "book.pdf",
        epub_path=out_dir / "book.epub",
        review_path=out_dir / "review.html",
        dashboard_path=out_dir / "index.html",
    )
    stage_files = [
        StageFileAudit(name=name, path=str(path), exists=path.exists())
        for name, path in _expected_stage_files(out_dir)
    ]
    missing = [item.path for item in stage_files if not item.exists]
    ok = validation.ok and package_report.ok and not missing
    return BuildAudit(
        ok=ok,
        title=book.title,
        page_count=len(book.pages),
        validation_ok=validation.ok,
        missing_stage_files=missing,
        stage_files=stage_files,
        package=package_report,
    )

