"""Lettering placement stage.

This module decides where captions and dialogue boxes go. The renderer consumes
the resulting plan instead of making placement decisions itself.
"""

from __future__ import annotations

from dataclasses import dataclass

from .layouts import get_layout
from .schema import Book


@dataclass(frozen=True)
class LetterBox:
    page: int
    panel: int
    kind: str
    text: str
    speaker: str | None
    bubble: str
    rect: dict[str, float]
    style: dict[str, str]


@dataclass(frozen=True)
class LetteringPlan:
    title: str
    boxes: list[LetterBox]


def _caption_style() -> dict[str, str]:
    return {
        "fill": "#f7efd2",
        "outline": "#101010",
        "text_fill": "#111111",
        "font": "caption",
    }


def _dialogue_style(bubble: str) -> dict[str, str]:
    fill = "#ffffff"
    if bubble == "thought":
        fill = "#eef7ff"
    elif bubble == "shout":
        fill = "#fff2a8"
    return {
        "fill": fill,
        "outline": "#101010",
        "text_fill": "#111111",
        "font": "dialogue",
    }


def create_lettering_plan(book: Book) -> LetteringPlan:
    boxes: list[LetterBox] = []
    for page in book.pages:
        layout = get_layout(page.layout)
        for index, (panel, rect) in enumerate(zip(page.panels, layout.panels), start=1):
            if panel.caption:
                boxes.append(
                    LetterBox(
                        page=page.number,
                        panel=index,
                        kind="caption",
                        text=panel.caption,
                        speaker=None,
                        bubble="rect",
                        rect={
                            "x": rect.x + rect.w * 0.025,
                            "y": rect.y + rect.h * 0.025,
                            "w": min(rect.w * 0.72, rect.w - rect.w * 0.05),
                            "h": rect.h * 0.18,
                        },
                        style=_caption_style(),
                    )
                )
            if panel.dialogue:
                text = panel.dialogue.upper()
                if panel.speaker:
                    text = f"{panel.speaker}: {text}"
                boxes.append(
                    LetterBox(
                        page=page.number,
                        panel=index,
                        kind="dialogue",
                        text=text,
                        speaker=panel.speaker,
                        bubble=panel.bubble,
                        rect={
                            "x": rect.x + rect.w * 0.42,
                            "y": rect.y + rect.h * 0.72,
                            "w": rect.w * 0.54,
                            "h": rect.h * 0.22,
                        },
                        style=_dialogue_style(panel.bubble),
                    )
                )
    return LetteringPlan(title=book.title, boxes=boxes)


def boxes_for_page(plan: LetteringPlan, page_number: int) -> list[LetterBox]:
    return [box for box in plan.boxes if box.page == page_number]

