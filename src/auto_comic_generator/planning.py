"""Layout planning stage.

This module converts the book schema into an explicit render plan. It does not
draw anything. The plan is useful for review, debugging, and future AI layout
selection.
"""

from __future__ import annotations

from dataclasses import dataclass

from .layouts import get_layout
from .schema import Book


@dataclass(frozen=True)
class PlannedPanel:
    index: int
    rect: dict[str, float]
    has_image: bool
    has_caption: bool
    has_dialogue: bool
    speaker: str | None
    bubble: str


@dataclass(frozen=True)
class PlannedPage:
    number: int
    layout: str
    purpose: str
    panel_count: int
    panels: list[PlannedPanel]


@dataclass(frozen=True)
class LayoutPlan:
    title: str
    page_size: dict[str, int]
    pages: list[PlannedPage]


def create_layout_plan(book: Book) -> LayoutPlan:
    planned_pages: list[PlannedPage] = []
    for page in book.pages:
        layout = get_layout(page.layout)
        planned_panels = []
        for index, (panel, rect) in enumerate(zip(page.panels, layout.panels), start=1):
            planned_panels.append(
                PlannedPanel(
                    index=index,
                    rect={"x": rect.x, "y": rect.y, "w": rect.w, "h": rect.h},
                    has_image=panel.image is not None,
                    has_caption=panel.caption is not None,
                    has_dialogue=panel.dialogue is not None,
                    speaker=panel.speaker,
                    bubble=panel.bubble,
                )
            )
        planned_pages.append(
            PlannedPage(
                number=page.number,
                layout=page.layout,
                purpose=layout.purpose,
                panel_count=len(layout.panels),
                panels=planned_panels,
            )
        )

    return LayoutPlan(
        title=book.title,
        page_size={"width": book.width, "height": book.height},
        pages=planned_pages,
    )

