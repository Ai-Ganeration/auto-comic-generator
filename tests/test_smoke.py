from pathlib import Path
import json
from zipfile import ZipFile

from PIL import Image

from auto_comic_generator.audit import audit_build
from auto_comic_generator.pipeline import build_comic, inspect_comic
from auto_comic_generator.schema import load_book
from auto_comic_generator.validate import validate_book


def test_sample_manifest_valid():
    book = load_book(Path("samples/comic.json"))
    report = validate_book(book, Path("samples"))
    assert not report.errors
    assert len(book.pages) == 3


def test_build_sample_outputs(tmp_path):
    stale = tmp_path / "stages" / "99-stale.json"
    stale.parent.mkdir(parents=True)
    stale.write_text("{}")

    result = build_comic(Path("samples/comic.json"), tmp_path)

    pages = result["pages"]
    assert len(pages) == 3
    assert result["pdf"].exists()
    assert result["epub"].exists()
    assert result["review"].exists()
    assert result["report"].exists()
    assert result["dashboard"].exists()
    assert result["pipeline_manifest"].exists()
    assert result["normalized"].exists()
    assert result["validation"].exists()
    assert result["asset_inventory"].exists()
    assert result["layout_plan"].exists()
    assert result["lettering_plan"].exists()
    assert result["render_manifest"].exists()
    assert result["export_manifest"].exists()
    assert result["verification"].exists()
    assert not stale.exists()

    with Image.open(pages[0]) as page:
        assert page.size == (1600, 2560)

    with ZipFile(result["epub"]) as epub:
        names = set(epub.namelist())
    assert "mimetype" in names
    assert "OEBPS/content.opf" in names
    assert "OEBPS/page-001.xhtml" in names
    assert "OEBPS/images/page-001.png" in names

    report = json.loads(result["report"].read_text())
    assert report["validation"]["ok"] is True
    assert [stage["name"] for stage in report["stages"]] == [
        "pipeline_manifest",
        "normalize",
        "validate",
        "inventory_assets",
        "plan_layout",
        "plan_lettering",
        "render",
        "render_manifest",
        "export_pdf",
        "export_epub",
        "export_manifest",
        "review",
        "dashboard",
        "verify_package",
    ]

    pipeline_manifest = json.loads(result["pipeline_manifest"].read_text())
    assert pipeline_manifest["stages"][0]["owner"] == "schema.py"
    assert pipeline_manifest["stages"][-1]["name"] == "verify_package"

    layout_plan = json.loads(result["layout_plan"].read_text())
    assert layout_plan["pages"][0]["purpose"] == "One full-page impact panel."

    asset_inventory = json.loads(result["asset_inventory"].read_text())
    assert len(asset_inventory["items"]) == 7
    assert asset_inventory["items"][0]["kind"] == "image"
    assert asset_inventory["items"][0]["width"] == 900

    lettering_plan = json.loads(result["lettering_plan"].read_text())
    assert len(lettering_plan["boxes"]) == 8
    assert lettering_plan["boxes"][0]["kind"] == "caption"

    render_manifest = json.loads(result["render_manifest"].read_text())
    assert render_manifest["pages"][0]["output"].endswith("page-001.png")
    assert render_manifest["pages"][0]["layout"] == "splash"

    export_manifest = json.loads(result["export_manifest"].read_text())
    assert len(export_manifest["inputs"]) == 3
    assert {item["kind"] for item in export_manifest["outputs"]} == {"pdf", "epub"}

    verification = json.loads(result["verification"].read_text())
    assert verification["ok"] is True
    assert len(verification["page_dimensions"]) == 3
    assert "OEBPS/content.opf" in verification["epub_entries"]
    assert any(item["path"].endswith("index.html") for item in verification["files"])

    dashboard = result["dashboard"].read_text()
    assert "Build dashboard" in dashboard
    assert "Stage Responsibilities" in dashboard
    assert "schema.py" in dashboard
    assert "Load comic JSON into the compiler data contract." in dashboard
    assert "stages/00-pipeline-manifest.json" in dashboard
    assert "stages/03-asset-inventory.json" in dashboard
    assert "stages/04-layout-plan.json" in dashboard
    assert "stages/06-render-manifest.json" in dashboard
    assert "stages/07-export-manifest.json" in dashboard
    assert "review.html" in dashboard

    audit = audit_build(Path("samples/comic.json"), tmp_path)
    assert audit.ok is True
    assert audit.package.ok is True
    assert not audit.missing_stage_files
    assert any(item.name == "pipeline_manifest" for item in audit.stage_files)


def test_inspect_sample_manifest():
    summary = inspect_comic(Path("samples/comic.json"))
    assert summary["validation"]["ok"] is True
    assert summary["page_count"] == 3
    assert summary["layouts"][0]["layout"] == "splash"
    assert summary["lettering_boxes"] == 8
    assert summary["assets"] == {"total": 7, "images": 1, "color_fills": 6}
