"""Named comic page layouts.

Layouts are expressed as normalized rectangles so renderers and validators can
share one inspectable source of truth. Coordinates are fractions of page width
and height: x, y, w, h.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Rect:
    x: float
    y: float
    w: float
    h: float


@dataclass(frozen=True)
class Layout:
    name: str
    purpose: str
    panels: tuple[Rect, ...]


GUTTER = 0.018
MARGIN = 0.045


def _inner() -> tuple[float, float, float, float]:
    return MARGIN, MARGIN, 1 - (MARGIN * 2), 1 - (MARGIN * 2)


def _stack(count: int) -> tuple[Rect, ...]:
    x, y, w, h = _inner()
    panel_h = (h - GUTTER * (count - 1)) / count
    return tuple(Rect(x, y + i * (panel_h + GUTTER), w, panel_h) for i in range(count))


LAYOUTS: dict[str, Layout] = {
    "splash": Layout(
        name="splash",
        purpose="One full-page impact panel.",
        panels=(Rect(*_inner()),),
    ),
    "two-stack": Layout(
        name="two-stack",
        purpose="Two stacked moments for contrast or before/after.",
        panels=_stack(2),
    ),
    "three-strip": Layout(
        name="three-strip",
        purpose="Three horizontal panels for clear narrative rhythm.",
        panels=_stack(3),
    ),
    "wide-then-two": Layout(
        name="wide-then-two",
        purpose="A wide establishing panel followed by two faster beats.",
        panels=(
            Rect(MARGIN, MARGIN, 1 - MARGIN * 2, 0.56),
            Rect(MARGIN, 0.56 + MARGIN + GUTTER, (1 - MARGIN * 2 - GUTTER) / 2, 1 - (0.56 + MARGIN * 2 + GUTTER)),
            Rect(MARGIN + (1 - MARGIN * 2 + GUTTER) / 2, 0.56 + MARGIN + GUTTER, (1 - MARGIN * 2 - GUTTER) / 2, 1 - (0.56 + MARGIN * 2 + GUTTER)),
        ),
    ),
    "six-grid": Layout(
        name="six-grid",
        purpose="Six compact panels for montage or rapid action.",
        panels=tuple(
            Rect(
                MARGIN + col * ((1 - MARGIN * 2 + GUTTER) / 2),
                MARGIN + row * (((1 - MARGIN * 2 - GUTTER * 2) / 3) + GUTTER),
                (1 - MARGIN * 2 - GUTTER) / 2,
                (1 - MARGIN * 2 - GUTTER * 2) / 3,
            )
            for row in range(3)
            for col in range(2)
        ),
    ),
}


def get_layout(name: str) -> Layout:
    try:
        return LAYOUTS[name]
    except KeyError as exc:
        known = ", ".join(sorted(LAYOUTS))
        raise ValueError(f"Unknown layout '{name}'. Known layouts: {known}") from exc

