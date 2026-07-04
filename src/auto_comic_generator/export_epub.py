"""Fixed-layout EPUB export from rendered page images."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZIP_STORED, ZipFile
import html
import uuid

from PIL import Image


def _page_xhtml(index: int, image_name: str, width: int, height: int) -> str:
    return f"""<?xml version="1.0" encoding="utf-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml">
<head>
  <meta charset="utf-8"/>
  <title>Page {index}</title>
  <meta name="viewport" content="width={width}, height={height}"/>
  <style>
    @page {{ margin: 0; }}
    html, body {{ margin: 0; padding: 0; width: {width}px; height: {height}px; }}
    img {{ display: block; width: {width}px; height: {height}px; }}
  </style>
</head>
<body><img src="images/{image_name}" alt="Page {index}"/></body>
</html>
"""


def export_epub(page_paths: list[Path], out_path: Path, title: str) -> Path:
    if not page_paths:
        raise ValueError("No pages supplied for EPUB export.")
    out_path.parent.mkdir(parents=True, exist_ok=True)

    book_id = f"urn:uuid:{uuid.uuid4()}"
    modified = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    safe_title = html.escape(title)

    image_info: list[tuple[Path, str, int, int]] = []
    for index, path in enumerate(page_paths, start=1):
        with Image.open(path) as image:
            width, height = image.size
        image_info.append((path, f"page-{index:03d}.png", width, height))

    manifest_items = []
    spine_items = []
    nav_items = []
    for index, (_, image_name, _, _) in enumerate(image_info, start=1):
        manifest_items.append(
            f'<item id="page-{index:03d}" href="page-{index:03d}.xhtml" media-type="application/xhtml+xml"/>'
        )
        manifest_items.append(
            f'<item id="image-{index:03d}" href="images/{image_name}" media-type="image/png"/>'
        )
        spine_items.append(f'<itemref idref="page-{index:03d}"/>')
        nav_items.append(f'<li><a href="page-{index:03d}.xhtml">Page {index}</a></li>')

    manifest_items.append(
        '<item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>'
    )

    content_opf = f"""<?xml version="1.0" encoding="UTF-8"?>
<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="bookid">
  <metadata xmlns:dc="http://purl.org/dc/elements/1.1/">
    <dc:identifier id="bookid">{book_id}</dc:identifier>
    <dc:title>{safe_title}</dc:title>
    <dc:language>en</dc:language>
    <meta property="dcterms:modified">{modified}</meta>
    <meta property="rendition:layout">pre-paginated</meta>
    <meta property="rendition:orientation">portrait</meta>
    <meta property="rendition:spread">none</meta>
  </metadata>
  <manifest>
    {chr(10).join(manifest_items)}
  </manifest>
  <spine>
    {chr(10).join(spine_items)}
  </spine>
</package>
"""

    nav_xhtml = f"""<?xml version="1.0" encoding="utf-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops">
<head><title>{safe_title}</title></head>
<body>
  <nav epub:type="toc">
    <ol>
      {chr(10).join(nav_items)}
    </ol>
  </nav>
</body>
</html>
"""

    with ZipFile(out_path, "w") as epub:
        epub.writestr("mimetype", "application/epub+zip", compress_type=ZIP_STORED)
        epub.writestr(
            "META-INF/container.xml",
            """<?xml version="1.0"?>
<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">
  <rootfiles>
    <rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/>
  </rootfiles>
</container>
""",
            compress_type=ZIP_DEFLATED,
        )
        epub.writestr("OEBPS/content.opf", content_opf, compress_type=ZIP_DEFLATED)
        epub.writestr("OEBPS/nav.xhtml", nav_xhtml, compress_type=ZIP_DEFLATED)
        for index, (path, image_name, width, height) in enumerate(image_info, start=1):
            epub.writestr(
                f"OEBPS/page-{index:03d}.xhtml",
                _page_xhtml(index, image_name, width, height),
                compress_type=ZIP_DEFLATED,
            )
            epub.write(path, f"OEBPS/images/{image_name}", compress_type=ZIP_DEFLATED)

    return out_path

