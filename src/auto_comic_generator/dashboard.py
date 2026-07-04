"""Human-readable build dashboard."""

from __future__ import annotations

from html import escape
from pathlib import Path


def _rel(path: Path, root: Path) -> str:
    return str(path.relative_to(root))


def write_dashboard_html(
    out_path: Path,
    *,
    title: str,
    page_count: int,
    validation_ok: bool,
    stage_definitions: list,
    stage_artifacts: list[tuple[str, Path]],
    page_paths: list[Path],
    pdf_path: Path,
    epub_path: Path,
    review_path: Path,
    build_report_path: Path,
) -> Path:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    root = out_path.parent
    status = "passed" if validation_ok else "failed"
    stage_links = "\n".join(
        f'        <li><span>{escape(name)}</span><a href="{escape(_rel(path, root))}">{escape(_rel(path, root))}</a></li>'
        for name, path in stage_artifacts
    )
    stage_rows = "\n".join(
        "          <tr>"
        f"<td>{escape(stage.name)}</td>"
        f"<td>{escape(stage.owner)}</td>"
        f"<td>{escape(stage.description)}</td>"
        f"<td>{escape(stage.artifact or '')}</td>"
        "</tr>"
        for stage in stage_definitions
    )
    page_links = "\n".join(
        f'        <li><a href="{escape(_rel(path, root))}">{escape(path.name)}</a></li>'
        for path in page_paths
    )
    out_path.write_text(
        f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8">
    <title>{escape(title)} Build Dashboard</title>
    <style>
      body {{
        margin: 0;
        background: #f4f1ea;
        color: #171717;
        font-family: Arial, sans-serif;
      }}
      header {{
        background: #171717;
        color: #f7f2e8;
        padding: 24px 32px;
      }}
      h1 {{
        margin: 0 0 8px;
        font-size: 28px;
      }}
      main {{
        max-width: 960px;
        margin: 0 auto;
        padding: 28px 24px 48px;
      }}
      section {{
        border-top: 1px solid #c8c0b0;
        padding: 20px 0;
      }}
      h2 {{
        font-size: 18px;
        margin: 0 0 12px;
      }}
      ul {{
        list-style: none;
        margin: 0;
        padding: 0;
      }}
      li {{
        display: flex;
        justify-content: space-between;
        gap: 16px;
        padding: 8px 0;
        border-bottom: 1px solid #e2dacb;
      }}
      a {{
        color: #0b5cad;
      }}
      table {{
        border-collapse: collapse;
        width: 100%;
      }}
      th, td {{
        border-bottom: 1px solid #e2dacb;
        padding: 9px 8px;
        text-align: left;
        vertical-align: top;
      }}
      th {{
        color: #6c6253;
        font-size: 12px;
        text-transform: uppercase;
        letter-spacing: 0.08em;
      }}
      .summary {{
        display: flex;
        gap: 24px;
        flex-wrap: wrap;
      }}
      .summary div {{
        min-width: 140px;
      }}
      .label {{
        color: #6c6253;
        font-size: 12px;
        text-transform: uppercase;
        letter-spacing: 0.08em;
      }}
      .value {{
        font-size: 20px;
        font-weight: 700;
      }}
    </style>
  </head>
  <body>
    <header>
      <h1>{escape(title)}</h1>
      <div>Build dashboard</div>
    </header>
    <main>
      <section class="summary">
        <div><div class="label">Pages</div><div class="value">{page_count}</div></div>
        <div><div class="label">Validation</div><div class="value">{status}</div></div>
      </section>
      <section>
        <h2>Primary Outputs</h2>
        <ul>
          <li><span>Review flipbook</span><a href="{escape(_rel(review_path, root))}">{escape(_rel(review_path, root))}</a></li>
          <li><span>PDF</span><a href="{escape(_rel(pdf_path, root))}">{escape(_rel(pdf_path, root))}</a></li>
          <li><span>EPUB</span><a href="{escape(_rel(epub_path, root))}">{escape(_rel(epub_path, root))}</a></li>
          <li><span>Build report</span><a href="{escape(_rel(build_report_path, root))}">{escape(_rel(build_report_path, root))}</a></li>
        </ul>
      </section>
      <section>
        <h2>Stage Responsibilities</h2>
        <table>
          <thead><tr><th>Stage</th><th>Owner</th><th>Purpose</th><th>Artifact</th></tr></thead>
          <tbody>
{stage_rows}
          </tbody>
        </table>
      </section>
      <section>
        <h2>Stage Artifacts</h2>
        <ul>
{stage_links}
        </ul>
      </section>
      <section>
        <h2>Rendered Pages</h2>
        <ul>
{page_links}
        </ul>
      </section>
    </main>
  </body>
</html>
""",
        encoding="utf-8",
    )
    return out_path
