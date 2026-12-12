"""Unit tests for refgraph parsers."""

from __future__ import annotations

import json
from pathlib import Path

from refgraph.parsers import (
    parse_bibtex,
    parse_literature_matrix,
    parse_lockfile,
    parse_paper_notes,
    parse_problem_alignment,
)


def test_parse_bibtex_handles_nested_braces_and_fields(tmp_path: Path) -> None:
    bib = tmp_path / "refs.bib"
    bib.write_text(
        """
@article{alpha2024test,
    author = {Alpha, Alice and Beta, Bob},
    title = {{A {Smart} System for Farmers}},
    journal = {Journal of Testing},
    year = {2024},
    doi = {10.1234/alpha.2024}
}
@inproceedings{gamma2025conf,
    author = "Gamma, Gina",
    title = "Offline UX Patterns",
    booktitle = "HCI Conf",
    year = 2025
}
""",
        encoding="utf-8",
    )
    entries = parse_bibtex(bib)
    assert set(entries.keys()) == {"alpha2024test", "gamma2025conf"}
    assert entries["alpha2024test"]["year"] == 2024
    assert entries["alpha2024test"]["venue"] == "Journal of Testing"
    assert entries["alpha2024test"]["doi"] == "10.1234/alpha.2024"
    assert entries["gamma2025conf"]["year"] == 2025
    assert entries["gamma2025conf"]["venue"] == "HCI Conf"


def test_parse_lockfile(tmp_path: Path) -> None:
    lock = tmp_path / "references.lock.json"
    lock.write_text(
        json.dumps(
            {
                "schema_version": 1,
                "entries": [
                    {
                        "citekey": "alpha2024test",
                        "scope": "verified",
                        "tier": "core",
                        "title": "Alpha Title",
                        "year": 2024,
                        "doi": "10.1234/alpha",
                        "sources": {"landing_url": "https://doi.org/10.1234/alpha"},
                    }
                ],
            }
        ),
        encoding="utf-8",
    )
    parsed = parse_lockfile(lock)
    assert parsed["alpha2024test"]["tier"] == "core"
    assert parsed["alpha2024test"]["url"] == "https://doi.org/10.1234/alpha"


def test_parse_paper_notes(tmp_path: Path) -> None:
    notes_dir = tmp_path / "notes"
    notes_dir.mkdir()
    (notes_dir / "_template.md").write_text("# Template", encoding="utf-8")
    (notes_dir / "alpha2024test.md").write_text(
        """# Paper Note: `alpha2024test`
- **Paper Type**: `[x] Empirical Study` | `[ ] SLR`
- **Geographic / Domain Context**: Indonesia — East Java
- **Themes Supported**: `Offline-First`, `Smallholder UX`, `Adoption Barriers`.
- **Claims We Can Cite This Paper For**:
  - 72% of farmers are smallholders (`\\parencite{alpha2024test}`).
  - Connectivity is unreliable in rural areas.
- **Critical Reflection / Gap Trigger**: No mobile prototype was field-tested.
""",
        encoding="utf-8",
    )
    notes = parse_paper_notes(notes_dir, tmp_path)
    assert "_template" not in notes
    assert "alpha2024test" in notes
    n = notes["alpha2024test"]
    assert n.paper_type == "Empirical Study"
    assert n.context == "Indonesia — East Java"
    assert n.themes == ["Offline-First", "Smallholder UX", "Adoption Barriers"]
    assert len(n.claims) == 2
    assert "field-tested" in n.gap_trigger


def test_parse_literature_matrix_and_alignment(tmp_path: Path) -> None:
    mat = tmp_path / "matrix.md"
    mat.write_text(
        """
### C. Recurring Challenges Across Literature
| Challenge Dimension | Supporting Papers | Concrete Verified Evidence |
| --- | --- | --- |
| **1. UI Complexity** | `alpha2024test`, `gamma2025conf` | High friction in mobile forms. |

## 3. Confirmed Research Gaps
| Gap ID | Research Gap Statement | Evidence Trail |
| --- | --- | --- |
| **GAP-1** | **Offline Recordkeeping Gap**: No local-first app exists. | `alpha2024test`, `gamma2025conf` |
""",
        encoding="utf-8",
    )
    parsed_mat = parse_literature_matrix(mat)
    assert len(parsed_mat.challenges) == 1
    assert parsed_mat.challenges[0]["citekeys"] == ["alpha2024test", "gamma2025conf"]
    assert len(parsed_mat.gaps) == 1
    assert parsed_mat.gaps[0]["id"] == "GAP-1"

    aln = tmp_path / "alignment.md"
    aln.write_text(
        """
- **Tiga Celah Penelitian Utama**:
  1. ***Practical Gap***: Farmers rely on paper (`alpha2024test`).
  2. ***Design Gap***: Offline UX patterns are untested (`gamma2025conf`).

| ID | Celah Terkait | Research Question (RQ) | Research Objective (RO) | Metode / Artefak | Metrik & Target |
| --- | --- | --- | --- | --- | --- |
| **1** | *Practical Gap* | How do farmers record data? | Identify AS-IS workflows. | FINA (`alpha2024test`) | Validated AS-IS |
| **2** | *Design Gap* | How to design offline sFMIS? | Build offline mobile sFMIS. | DSRM (`gamma2025conf`) | 0 data loss |
""",
        encoding="utf-8",
    )
    parsed_aln = parse_problem_alignment(aln)
    assert len(parsed_aln.macro_gaps) == 2
    assert len(parsed_aln.rqs) == 2
    assert len(parsed_aln.ros) == 2
    assert parsed_aln.alignment_links[0]["gap_id"] == "MGAP-practical-gap"
    assert parsed_aln.alignment_links[1]["citekeys"] == ["gamma2025conf"]
