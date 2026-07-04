"""Human review artifacts."""

from __future__ import annotations

from pathlib import Path


def write_review_html(page_paths: list[Path], out_path: Path, title: str) -> Path:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    pages = "\n".join(
        f'      <img src="{path.relative_to(out_path.parent)}" alt="{path.stem}">'
        for path in page_paths
    )
    out_path.write_text(
        f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8">
    <title>{title} Review</title>
    <style>
      body {{
        margin: 0;
        background: #171717;
        color: #f4f4f4;
        font-family: Arial, sans-serif;
      }}
      header {{
        position: sticky;
        top: 0;
        z-index: 2;
        background: #111;
        border-bottom: 1px solid #333;
        padding: 14px 20px;
      }}
      h1 {{
        margin: 0;
        font-size: 18px;
      }}
      main {{
        display: flex;
        flex-direction: column;
        align-items: center;
        gap: 24px;
        padding: 24px;
      }}
      img {{
        width: min(92vw, 520px);
        height: auto;
        box-shadow: 0 8px 30px rgba(0, 0, 0, 0.55);
        background: white;
      }}
    </style>
  </head>
  <body>
    <header><h1>{title}</h1></header>
    <main>
{pages}
    </main>
  </body>
</html>
""",
        encoding="utf-8",
    )
    return out_path

