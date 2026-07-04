"""Render structured comic pages to full-page PNG images."""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from .layouts import Rect, get_layout
from .lettering import LetterBox, LetteringPlan, boxes_for_page, create_lettering_plan
from .schema import Book, Page, Panel


def _font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/Library/Fonts/Arial Bold.ttf" if bold else "/Library/Fonts/Arial.ttf",
    ]
    for candidate in candidates:
        path = Path(candidate)
        if path.exists():
            return ImageFont.truetype(str(path), size=size)
    return ImageFont.load_default()


def _xywh(rect: Rect, width: int, height: int) -> tuple[int, int, int, int]:
    x = int(rect.x * width)
    y = int(rect.y * height)
    w = int(rect.w * width)
    h = int(rect.h * height)
    return x, y, w, h


def _fit_image(path: Path, size: tuple[int, int]) -> Image.Image:
    image = Image.open(path).convert("RGB")
    target_w, target_h = size
    src_w, src_h = image.size
    scale = max(target_w / src_w, target_h / src_h)
    resized = image.resize((int(src_w * scale), int(src_h * scale)), Image.Resampling.LANCZOS)
    left = max(0, (resized.width - target_w) // 2)
    top = max(0, (resized.height - target_h) // 2)
    return resized.crop((left, top, left + target_w, top + target_h))


def _wrap(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.ImageFont, max_width: int) -> list[str]:
    words = text.split()
    lines: list[str] = []
    current: list[str] = []
    for word in words:
        test = " ".join(current + [word])
        if draw.textbbox((0, 0), test, font=font)[2] <= max_width:
            current.append(word)
        else:
            if current:
                lines.append(" ".join(current))
            current = [word]
    if current:
        lines.append(" ".join(current))
    return lines or [""]


def _draw_text_box(
    draw: ImageDraw.ImageDraw,
    xy: tuple[int, int],
    text: str,
    max_width: int,
    font: ImageFont.ImageFont,
    fill: str,
    outline: str,
    text_fill: str,
    padding: int,
) -> tuple[int, int, int, int]:
    lines = _wrap(draw, text, font, max_width - padding * 2)
    line_h = max(1, draw.textbbox((0, 0), "Ag", font=font)[3] + 8)
    box_w = max_width
    box_h = padding * 2 + line_h * len(lines)
    x, y = xy
    draw.rounded_rectangle((x, y, x + box_w, y + box_h), radius=16, fill=fill, outline=outline, width=4)
    for i, line in enumerate(lines):
        draw.text((x + padding, y + padding + i * line_h), line, font=font, fill=text_fill)
    return x, y, x + box_w, y + box_h


def _draw_panel(
    canvas: Image.Image,
    draw: ImageDraw.ImageDraw,
    panel: Panel,
    rect: tuple[int, int, int, int],
    base_dir: Path,
) -> None:
    x, y, w, h = rect
    draw.rectangle((x, y, x + w, y + h), fill=panel.background)
    if panel.image:
        panel_image = _fit_image(base_dir / panel.image, (w, h))
        canvas.paste(panel_image, (x, y))

    border = max(4, canvas.width // 220)
    draw.rectangle((x, y, x + w, y + h), outline="#050505", width=border)


def _draw_letter_box(canvas: Image.Image, draw: ImageDraw.ImageDraw, box: LetterBox) -> None:
    x = int(box.rect["x"] * canvas.width)
    y = int(box.rect["y"] * canvas.height)
    w = int(box.rect["w"] * canvas.width)
    font_size = max(24, canvas.width // 58)
    if box.style.get("font") == "dialogue":
        font_size = max(28, canvas.width // 48)
    padding = max(18, canvas.width // 80)
    _draw_text_box(
        draw,
        (x, y),
        box.text,
        max(w, 260),
        _font(font_size, bold=True),
        fill=box.style["fill"],
        outline=box.style["outline"],
        text_fill=box.style["text_fill"],
        padding=padding,
    )


def render_page(
    book: Book,
    page: Page,
    base_dir: Path,
    lettering_plan: LetteringPlan | None = None,
) -> Image.Image:
    canvas = Image.new("RGB", (book.width, book.height), page.background)
    draw = ImageDraw.Draw(canvas)
    layout = get_layout(page.layout)

    for panel, panel_rect in zip(page.panels, layout.panels):
        _draw_panel(canvas, draw, panel, _xywh(panel_rect, book.width, book.height), base_dir)

    if lettering_plan is None:
        lettering_plan = create_lettering_plan(book)
    for box in boxes_for_page(lettering_plan, page.number):
        _draw_letter_box(canvas, draw, box)

    footer_font = _font(max(20, book.width // 90), bold=True)
    draw.text((book.width - 120, book.height - 52), str(page.number), font=footer_font, fill="#222222")
    return canvas


def render_book(
    book: Book,
    out_dir: Path,
    base_dir: Path,
    lettering_plan: LetteringPlan | None = None,
) -> list[Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    if lettering_plan is None:
        lettering_plan = create_lettering_plan(book)
    paths: list[Path] = []
    for page in book.pages:
        image = render_page(book, page, base_dir, lettering_plan)
        path = out_dir / f"page-{page.number:03d}.png"
        image.save(path, "PNG")
        paths.append(path)
    return paths
