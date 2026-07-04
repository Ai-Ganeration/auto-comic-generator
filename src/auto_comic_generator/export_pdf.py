"""PDF export from rendered page images."""

from __future__ import annotations

from pathlib import Path

from PIL import Image


def export_pdf(page_paths: list[Path], out_path: Path) -> Path:
    if not page_paths:
        raise ValueError("No pages supplied for PDF export.")
    out_path.parent.mkdir(parents=True, exist_ok=True)

    images = [Image.open(path).convert("RGB") for path in page_paths]
    first, rest = images[0], images[1:]
    first.save(out_path, "PDF", save_all=True, append_images=rest, resolution=300.0)

    for image in images:
        image.close()
    return out_path

