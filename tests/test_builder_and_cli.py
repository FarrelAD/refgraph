"""Integration tests for graph building, diagnostics, rendering, and CLI."""

from __future__ import annotations

import json
from pathlib import Path

from typer.testing import CliRunner

from refgraph.builder import build_graph
from refgraph.cli import app
from refgraph.config import load_workspace_config
from refgraph.render import render_html

runner = CliRunner()


def _create_sample_workspace(root: Path) -> Path:
    (root / "document").mkdir(parents=True)
    (root / "research" / "notes").mkdir(parents=True)

    (root / "refman.toml").write_text(
        """[project]
lockfile = "references.lock.json"

[sources]
bibtex = ["document/references.bib"]
notes_dir = "research/notes"
""",
        encoding="utf-8",
    )

    (root / "refgraph.toml").write_text(
        """[project]
title = "Sample Research Graph"
output_dir = ".refgraph"
min_coverage_threshold = 2

[sources]
matrix = "research/02-literature-matrix.md"
alignment = "research/03-problem-alignment.md"

[[gaps]]
id = "GAP-CUSTOM"
label = "Custom Declarative Gap"
papers = ["alpha2024test"]
""",
        encoding="utf-8",
    )

    (root / "document" / "references.bib").write_text(
        """@article{alpha2024test,
  author = {Alpha, A.},
  title = {Alpha Paper},
  journal = {J1},
  year = {2024}
}
@article{beta2025test,
  author = {Beta, B.},
  title = {Beta Paper},
  journal = {J2},
  year = {2025}
}
@article{orphan2026test,
  author = {Orphan, O.},
  title = {Unlinked Paper},
  journal = {J3},
  year = {2026}
}
""",
        encoding="utf-8",
    )

    (root / "research" / "notes" / "alpha2024test.md").write_text(
        "- **Paper Type**: `[x] Empirical Study`\n- **Themes Supported**: `Offline`, `UX`\n",
        encoding="utf-8",
    )
    (root / "research" / "notes" / "beta2025test.md").write_text(
        "- **Paper Type**: `[x] SLR`\n- **Themes Supported**: `Offline`, `UX`\n",
        encoding="utf-8",
    )

    (root / "research" / "02-literature-matrix.md").write_text(
        """| Challenge Dimension | Supporting Papers | Concrete Verified Evidence |
| --- | --- | --- |
| **1. Connectivity** | `alpha2024test`, `beta2025test` | Rural signal drops. |

| Gap ID | Research Gap Statement | Evidence Trail |
| --- | --- | --- |
| **GAP-1** | **Offline Gap**: Missing offline sync. | `alpha2024test`, `beta2025test`, `ghost2020missing` |
""",
        encoding="utf-8",
    )

    (root / "research" / "03-problem-alignment.md").write_text(
        """1. ***Design Gap***: Offline UX not validated (`alpha2024test`, `beta2025test`).

| ID | Celah Terkait | Research Question (RQ) | Research Objective (RO) | Metode / Artefak | Metrik & Target |
| --- | --- | --- | --- | --- | --- |
| **1** | *Design Gap* | How to design? | Build prototype. | DSRM (`alpha2024test`) | TSR >= 80% |
""",
        encoding="utf-8",
    )
    return root


def test_build_graph_and_diagnostics(tmp_path: Path) -> None:
    _create_sample_workspace(tmp_path)
    cfg = load_workspace_config(root=tmp_path)
    doc = build_graph(cfg)

    assert doc.diagnostics.summary["total_papers"] == 3
    assert doc.diagnostics.orphan_papers == ["orphan2026test"]
    assert doc.diagnostics.papers_without_notes == ["orphan2026test"]
    assert any(u["citekey"] == "ghost2020missing" for u in doc.diagnostics.unresolved_citekeys)
    # alpha & beta share 2 themes + 1 challenge + 2 gaps = 5 shared items
    assert len(doc.paper_similarity) == 1
    assert doc.paper_similarity[0].shared_count == 5

    html_output = render_html(doc)
    assert "Sample Research Graph" in html_output
    assert "alpha2024test" in html_output
    assert "__REFGRAPH_DATA_JSON__" not in html_output
    assert "__REFGRAPH_TITLE__" not in html_output


def test_cli_build_and_check(tmp_path: Path) -> None:
    _create_sample_workspace(tmp_path)
    cfg_path = tmp_path / "refgraph.toml"
    out_html = tmp_path / "out" / "index.html"
    out_json = tmp_path / "out" / "graph.json"

    res_build = runner.invoke(
        app,
        ["build", "--config", str(cfg_path), "--out", str(out_html), "--json", str(out_json)],
    )
    assert res_build.exit_code == 0, res_build.output
    assert out_html.exists()
    assert out_json.exists()
    parsed_json = json.loads(out_json.read_text(encoding="utf-8"))
    assert parsed_json["schema_version"] == 1
    assert len(parsed_json["papers"]) == 3

    res_check = runner.invoke(app, ["check", "--config", str(cfg_path)])
    assert res_check.exit_code == 0, res_check.output
    assert "orphan2026test" in res_check.output

    res_strict = runner.invoke(app, ["check", "--config", str(cfg_path), "--strict"])
    assert res_strict.exit_code == 1
