"""Validation layer for inspectable preflight checks."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from .layouts import LAYOUTS
from .schema import Book


VALID_BUBBLES = {"round", "rect", "shout", "thought", "none"}


@dataclass
class ValidationReport:
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not self.errors


def _word_count(text: str | None) -> int:
    return len((text or "").split())


def validate_book(book: Book, base_dir: Path) -> ValidationReport:
    report = ValidationReport()

    if book.width <= 0 or book.height <= 0:
        report.errors.append("Book width and height must be positive.")
    if not book.pages:
        report.errors.append("Book must contain at least one page.")

    seen_numbers: set[int] = set()
    for page in book.pages:
        if page.number in seen_numbers:
            report.errors.append(f"Duplicate page number: {page.number}.")
        seen_numbers.add(page.number)

        layout = LAYOUTS.get(page.layout)
        if layout is None:
            report.errors.append(f"Page {page.number}: unknown layout '{page.layout}'.")
            continue

        if len(page.panels) != len(layout.panels):
            report.errors.append(
                f"Page {page.number}: layout '{page.layout}' expects "
                f"{len(layout.panels)} panel(s), got {len(page.panels)}."
            )

        for index, panel in enumerate(page.panels, start=1):
            if panel.bubble not in VALID_BUBBLES:
                report.errors.append(
                    f"Page {page.number} panel {index}: unknown bubble style '{panel.bubble}'."
                )
            if _word_count(panel.caption) > 35:
                report.errors.append(
                    f"Page {page.number} panel {index}: caption exceeds 35 words."
                )
            if _word_count(panel.dialogue) > 30:
                report.errors.append(
                    f"Page {page.number} panel {index}: dialogue exceeds 30 words."
                )
            if panel.image:
                image_path = (base_dir / panel.image).resolve()
                if not image_path.exists():
                    report.errors.append(
                        f"Page {page.number} panel {index}: image not found: {panel.image}."
                    )
            if panel.dialogue and not panel.speaker:
                report.warnings.append(
                    f"Page {page.number} panel {index}: dialogue has no speaker label."
                )

    return report

