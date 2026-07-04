"""Export manifest stage.

Records the rendered inputs used for package exports and the package outputs
produced from them.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ExportFile:
    kind: str
    path: str
    exists: bool
    size_bytes: int


@dataclass(frozen=True)
class ExportManifest:
    inputs: list[str]
    outputs: list[ExportFile]


def _export_file(kind: str, path: Path) -> ExportFile:
    return ExportFile(
        kind=kind,
        path=str(path),
        exists=path.exists(),
        size_bytes=path.stat().st_size if path.exists() else 0,
    )


def create_export_manifest(
    *,
    page_paths: list[Path],
    pdf_path: Path,
    epub_path: Path,
) -> ExportManifest:
    return ExportManifest(
        inputs=[str(path) for path in page_paths],
        outputs=[
            _export_file("pdf", pdf_path),
            _export_file("epub", epub_path),
        ],
    )

