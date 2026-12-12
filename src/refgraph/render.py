"""Render a GraphDocument into a self-contained offline interactive HTML file and optional JSON."""

from __future__ import annotations

import html
import json
from importlib import resources
from pathlib import Path

from refgraph.schema import GraphDocument

DATA_PLACEHOLDER = "__REFGRAPH_DATA_JSON__"
TITLE_PLACEHOLDER = "__REFGRAPH_TITLE__"


def _load_template() -> str:
    asset = resources.files("refgraph").joinpath("assets/template.html")
    return asset.read_text(encoding="utf-8")


def render_html(doc: GraphDocument) -> str:
    """Return a single self-contained HTML string with embedded graph JSON."""
    template = _load_template()
    payload = json.dumps(doc.to_dict(), ensure_ascii=False)
    # Prevent accidental </script> termination inside embedded JSON
    safe_payload = payload.replace("</", "<\\/")
    safe_title = html.escape(doc.title, quote=True)
    return template.replace(TITLE_PLACEHOLDER, safe_title).replace(DATA_PLACEHOLDER, safe_payload)


def write_outputs(
    doc: GraphDocument,
    html_path: Path,
    json_path: Path | None = None,
) -> tuple[Path, Path | None]:
    """Write interactive HTML (and optional JSON) to disk, creating parent directories."""
    html_path.parent.mkdir(parents=True, exist_ok=True)
    html_path.write_text(render_html(doc), encoding="utf-8")

    written_json: Path | None = None
    if json_path is not None:
        json_path.parent.mkdir(parents=True, exist_ok=True)
        json_path.write_text(
            json.dumps(doc.to_dict(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )
        written_json = json_path

    return html_path, written_json
