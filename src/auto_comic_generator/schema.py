"""Data contract for the comic compiler.

This module intentionally contains no rendering or export behavior. It defines
the shape of a comic that every other layer consumes.
"""

from __future__ import annotations

from dataclasses import dataclass, field
import json
from pathlib import Path
from typing import Any, Literal


BubbleStyle = Literal["round", "rect", "shout", "thought", "none"]


@dataclass(frozen=True)
class Panel:
    background: str = "#222222"
    image: str | None = None
    caption: str | None = None
    dialogue: str | None = None
    speaker: str | None = None
    bubble: BubbleStyle = "round"


@dataclass(frozen=True)
class Page:
    number: int
    layout: str
    panels: list[Panel]
    background: str = "#ffffff"


@dataclass(frozen=True)
class Book:
    title: str
    pages: list[Page]
    width: int = 1600
    height: int = 2560
    metadata: dict[str, Any] = field(default_factory=dict)


def _panel_from_dict(raw: dict[str, Any]) -> Panel:
    return Panel(
        background=str(raw.get("background", "#222222")),
        image=raw.get("image"),
        caption=raw.get("caption"),
        dialogue=raw.get("dialogue"),
        speaker=raw.get("speaker"),
        bubble=raw.get("bubble", "round"),
    )


def _page_from_dict(raw: dict[str, Any], index: int) -> Page:
    panels = [_panel_from_dict(panel) for panel in raw.get("panels", [])]
    return Page(
        number=int(raw.get("number", index + 1)),
        layout=str(raw.get("layout", "")),
        panels=panels,
        background=str(raw.get("background", "#ffffff")),
    )


def book_from_dict(raw: dict[str, Any]) -> Book:
    pages = [_page_from_dict(page, i) for i, page in enumerate(raw.get("pages", []))]
    return Book(
        title=str(raw.get("title", "Untitled Comic")),
        width=int(raw.get("width", 1600)),
        height=int(raw.get("height", 2560)),
        pages=pages,
        metadata=dict(raw.get("metadata", {})),
    )


def load_book(path: Path) -> Book:
    return book_from_dict(json.loads(path.read_text(encoding="utf-8")))

