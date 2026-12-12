"""Tests for config discovery, layout detection, and refgraph init."""

from __future__ import annotations

from pathlib import Path

from typer.testing import CliRunner

from refgraph import __version__
from refgraph.cli import app
from refgraph.config import detect_workspace_layout, load_workspace_config
from refgraph.parsers import parse_paper_notes

runner = CliRunner()


def test_detect_workspace_layout_and_init(tmp_path: Path) -> None:
    (tmp_path / "references.bib").write_text("@article{a2026, title={A}}\n", encoding="utf-8")
    (tmp_path / "notes").mkdir()
    layout = detect_workspace_layout(tmp_path)
    assert layout["bibtex"] == ["references.bib"]
    assert layout["notes_dir"] == "notes"
    assert layout["has_refman"] is False

    res = runner.invoke(app, ["init", "--root", str(tmp_path)])
    assert res.exit_code == 0, res.output
    cfg_path = tmp_path / "refgraph.toml"
    assert cfg_path.exists()
    content = cfg_path.read_text(encoding="utf-8")
    assert 'bibtex = ["references.bib"]' in content
    assert 'notes_dir = "notes"' in content

    # Running init again without --force fails safely
    res_dup = runner.invoke(app, ["init", "--root", str(tmp_path)])
    assert res_dup.exit_code == 1

    # Running with --force overwrites
    res_force = runner.invoke(app, ["init", "--root", str(tmp_path), "--force"])
    assert res_force.exit_code == 0

    cfg = load_workspace_config(root=tmp_path)
    assert cfg.bibtex_paths == [tmp_path / "references.bib"]
    assert cfg.notes_dir == tmp_path / "notes"


def test_init_inherits_refman_toml(tmp_path: Path) -> None:
    (tmp_path / "refman.toml").write_text(
        '[project]\nlockfile = "references.lock.json"\n[sources]\nbibtex = ["refs.bib"]\n',
        encoding="utf-8",
    )
    res = runner.invoke(app, ["init", "--root", str(tmp_path)])
    assert res.exit_code == 0, res.output
    content = (tmp_path / "refgraph.toml").read_text(encoding="utf-8")
    assert "auto-inherited from refman.toml" in content


def test_parse_yaml_frontmatter_note(tmp_path: Path) -> None:
    notes_dir = tmp_path / "notes"
    notes_dir.mkdir()
    (notes_dir / "ObsidianNote.md").write_text(
        """---
citekey: doe2026yaml
paper_type: "SLR"
context: Global South
tags: [Offline-First, Accessibility]
claims:
  - Offline cache improves resilience.
  - Clear status labels build trust.
gap_trigger: Needs empirical field testing.
---

Body text here.
""",
        encoding="utf-8",
    )
    notes = parse_paper_notes(notes_dir, tmp_path)
    assert "doe2026yaml" in notes
    n = notes["doe2026yaml"]
    assert n.paper_type == "SLR"
    assert n.context == "Global South"
    assert n.themes == ["Offline-First", "Accessibility"]
    assert len(n.claims) == 2
    assert "field testing" in n.gap_trigger


def test_cli_version_flag() -> None:
    res = runner.invoke(app, ["--version"])
    assert res.exit_code == 0
    assert f"refgraph {__version__}" in res.output
