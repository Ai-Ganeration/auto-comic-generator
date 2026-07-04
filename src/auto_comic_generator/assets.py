"""Asset inventory stage.

This records which panels depend on external images and which are generated
from simple color fills. It is inspectable input for future art-generation and
asset-optimization stages.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from PIL import Image

from .schema import Book


@dataclass(frozen=True)
class AssetItem:
    page: int
    panel: int
    kind: str
    source: str
    exists: bool
    size_bytes: int | None = None
    width: int | None = None
    height: int | None = None


@dataclass(frozen=True)
class AssetInventory:
    title: str
    items: list[AssetItem]


def create_asset_inventory(book: Book, base_dir: Path) -> AssetInventory:
    items: list[AssetItem] = []
    for page in book.pages:
        for index, panel in enumerate(page.panels, start=1):
            if panel.image:
                path = (base_dir / panel.image).resolve()
                width = None
                height = None
                if path.exists():
                    with Image.open(path) as image:
                        width, height = image.size
                items.append(
                    AssetItem(
                        page=page.number,
                        panel=index,
                        kind="image",
                        source=panel.image,
                        exists=path.exists(),
                        size_bytes=path.stat().st_size if path.exists() else None,
                        width=width,
                        height=height,
                    )
                )
            else:
                items.append(
                    AssetItem(
                        page=page.number,
                        panel=index,
                        kind="color",
                        source=panel.background,
                        exists=True,
                    )
                )
    return AssetInventory(title=book.title, items=items)

