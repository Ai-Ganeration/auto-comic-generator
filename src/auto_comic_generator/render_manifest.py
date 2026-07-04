"""Render manifest stage.

This maps source pages to rendered image files. It is the inspection boundary
between rendering and export packaging.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from .schema import Book


@dataclass(frozen=True)
class RenderedPage:
    number: int
    layout: str
    panel_count: int
    output: str


@dataclass(frozen=True)
class RenderManifest:
    title: str
    page_count: int
    pages: list[RenderedPage]


def create_render_manifest(book: Book, page_paths: list[Path]) -> RenderManifest:
    by_number = {
        int(path.stem.split("-")[-1]): path
        for path in page_paths
        if "-" in path.stem and path.stem.split("-")[-1].isdigit()
    }
    pages = [
        RenderedPage(
            number=page.number,
            layout=page.layout,
            panel_count=len(page.panels),
            output=str(by_number.get(page.number, "")),
        )
        for page in book.pages
    ]
    return RenderManifest(title=book.title, page_count=len(book.pages), pages=pages)

