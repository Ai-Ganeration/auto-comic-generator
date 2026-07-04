"""Post-build package verification.

The verifier checks generated artifacts after export and writes an inspectable
report. It is deliberately separate from exporters so packaging can be audited
without trusting the code that produced the files.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from zipfile import ZipFile

from PIL import Image

from .schema import Book


@dataclass(frozen=True)
class FileCheck:
    path: str
    exists: bool
    size_bytes: int


@dataclass
class VerificationReport:
    ok: bool = True
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    files: list[FileCheck] = field(default_factory=list)
    page_dimensions: list[dict] = field(default_factory=list)
    epub_entries: list[str] = field(default_factory=list)

    def fail(self, message: str) -> None:
        self.ok = False
        self.errors.append(message)


def _file_check(path: Path) -> FileCheck:
    return FileCheck(
        path=str(path),
        exists=path.exists(),
        size_bytes=path.stat().st_size if path.exists() else 0,
    )


def verify_package(
    *,
    book: Book,
    page_paths: list[Path],
    pdf_path: Path,
    epub_path: Path,
    review_path: Path,
    dashboard_path: Path,
) -> VerificationReport:
    report = VerificationReport()

    for path in [*page_paths, pdf_path, epub_path, review_path, dashboard_path]:
        check = _file_check(path)
        report.files.append(check)
        if not check.exists:
            report.fail(f"Missing artifact: {path}")
        elif check.size_bytes <= 0:
            report.fail(f"Empty artifact: {path}")

    if len(page_paths) != len(book.pages):
        report.fail(f"Expected {len(book.pages)} rendered pages, found {len(page_paths)}.")

    for index, path in enumerate(page_paths, start=1):
        if not path.exists():
            continue
        with Image.open(path) as image:
            width, height = image.size
        report.page_dimensions.append(
            {"page": index, "path": str(path), "width": width, "height": height}
        )
        if (width, height) != (book.width, book.height):
            report.fail(
                f"Page {index} has size {width}x{height}; expected {book.width}x{book.height}."
            )

    if epub_path.exists():
        with ZipFile(epub_path) as epub:
            names = epub.namelist()
        report.epub_entries = names
        if not names or names[0] != "mimetype":
            report.fail("EPUB first entry must be mimetype.")
        required = {
            "mimetype",
            "META-INF/container.xml",
            "OEBPS/content.opf",
            "OEBPS/nav.xhtml",
        }
        for index in range(1, len(book.pages) + 1):
            required.add(f"OEBPS/page-{index:03d}.xhtml")
            required.add(f"OEBPS/images/page-{index:03d}.png")
        missing = sorted(required - set(names))
        for entry in missing:
            report.fail(f"EPUB missing entry: {entry}")

    return report
