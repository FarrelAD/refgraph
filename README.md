# `refgraph`

<img src="assets/refgraph-mascot.png" alt="Refgraph mascot: a friendly snake connecting colored research graph nodes" width="220">

[![CI](https://github.com/LostDocument/refgraph/actions/workflows/ci.yml/badge.svg)](https://github.com/LostDocument/refgraph/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/LostDocument/refgraph)](https://github.com/LostDocument/refgraph/releases)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

> **See how your literature connects to your research objectives** — turn BibTeX files, reading notes, and synthesis matrices into an interactive, offline alignment graph (*benang merah*), paper similarity network, and orphan-reference dashboard.

Bibliometric tools like Connected Papers or ResearchRabbit map *who cites whom*, not *how a paper supports your specific research gap, question, or objective*. Once a thesis or literature review grows past ~15–20 papers, flat Markdown tables make it hard to spot orphan references, thinly supported objectives, or clusters of overlapping papers.

**`refgraph`** solves this as a lightweight companion to [`refman`](https://github.com/LostDocument/refman) (or standalone in any BibTeX project):
- **Reads what you already maintain**: BibTeX (`.bib`), optional `references.lock.json` from `refman`, Markdown reading notes (YAML frontmatter or `- **Key**: Value`), literature matrices, and alignment matrices.
- **Portable declarative mode**: Add optional `[[themes]]`, `[[gaps]]`, `[[objectives]]`, and `[[edges]]` blocks in `refgraph.toml` for repositories without Markdown synthesis tables.
- **Zero-CDN offline HTML output**: Generates a single self-contained `.refgraph/index.html` with no external CDN calls and no Node.js required at runtime (UI source lives in `frontend/` using Preact + TypeScript + Vite).

---

## Preview

Generated from the included generic demo workspace ([`examples/demo/`](examples/demo/)):

**Alignment Graph (*Benang Merah*)** — click any paper, challenge, gap, RQ, or RO to trace its complete upstream/downstream lineage and inspect verified claims:

![Alignment Graph highlighting lineage from a paper through challenges, gaps, RQ, and RO with the Inspector Drawer open](assets/screenshots/alignment-graph.png)

<table>
  <tr>
    <td width="50%" valign="top">
      <img src="assets/screenshots/paper-network.png" alt="Force-directed Paper Network colored by publication year showing clusters and an isolated orphan paper" />
      <br />
      <sub><strong>Paper Network</strong> — force-directed similarity graph linked by shared themes, challenges, and gaps (colored by publication year; orphan papers float isolated).</sub>
    </td>
    <td width="50%" valign="top">
      <img src="assets/screenshots/coverage-dashboard.png" alt="Coverage & Diagnostics Dashboard with KPI cards, heatmap matrix, and orphan/health panels" />
      <br />
      <sub><strong>Coverage &amp; Diagnostics</strong> — KPI summary, sortable heatmap (<code>Papers × Gaps/Challenges/ROs/Themes</code>), and orphan / missing-note / unresolved-citekey checks.</sub>
    </td>
  </tr>
</table>

---

## Features

- **Alignment Graph (*Benang Merah*)**: Layered SVG flow (`Papers → Challenges / Themes → Research Gaps → RQs → ROs`) with click-to-highlight lineage tracing, search/tier filters, SVG export, and an Inspector Drawer displaying verified claims and gap triggers.
- **Paper Network**: Force-directed paper-to-paper similarity graph connected by shared themes, challenges, and gaps, with an adjustable minimum shared-link threshold.
- **Coverage & Diagnostics Dashboard**: KPI summary cards, sortable heatmap (`Papers × Gaps`, `Papers × Challenges`, `Papers × ROs`, `Papers × Themes`), plus orphan-reference, missing-note, thin-coverage, and unresolved-citekey diagnostics.
- **Terminal Diagnostics (`refgraph check`)**: Fast Rich tables for coverage audits and optional `--strict` CI checks.
- **Optional `refman` Integration**: Automatically inherits `bibtex`, `lockfile`, and `notes_dir` paths from `refman.toml` if present.

---

## Installation

### Standalone Binary (No Python, `uv`, or `git` required)

Prebuilt standalone executables are published on [GitHub Releases](https://github.com/LostDocument/refgraph/releases) for Windows (`x86_64`), macOS (`arm64` & `x86_64`), and Linux (`x86_64`), verified against `SHA256SUMS.txt`.

**Windows (PowerShell):**

```powershell
irm https://github.com/LostDocument/refgraph/releases/latest/download/install.ps1 | iex
```

**macOS & Linux:**

```bash
curl -LsSf https://github.com/LostDocument/refgraph/releases/latest/download/install.sh | sh
```

You can also download the `.zip` / `.tar.gz` archive directly from [GitHub Releases](https://github.com/LostDocument/refgraph/releases) and place `refgraph` (`refgraph.exe`) on your `PATH`.

> **Note:** Standalone binaries are currently unsigned. On Windows SmartScreen, choose *More info -> Run anyway*; on macOS Gatekeeper, run `xattr -d com.apple.quarantine "$(which refgraph)"` if prompted.

### Python / Developer Install (`uv` or `pip`)

```bash
# Install globally with uv (latest release tag or main branch)
uv tool install git+https://github.com/LostDocument/refgraph@v0.2.0
uv tool install git+https://github.com/LostDocument/refgraph

# Or run without installing (uvx)
uvx --from git+https://github.com/LostDocument/refgraph refgraph --help

# Or install with pip
pip install git+https://github.com/LostDocument/refgraph
```

---

## Quickstart

```bash
# 1. Initialize refgraph.toml in your thesis or research repository
refgraph init

# 2. Check alignment coverage, orphan papers, and unresolved citekeys
refgraph check

# 3. Build interactive offline HTML (+ optional normalized JSON)
refgraph build --json .refgraph/graph.json

# 4. Build and open in your local browser
refgraph serve

# Or try it immediately on the bundled demo workspace
refgraph serve --root examples/demo
```

Sample output from `refgraph check --root examples/demo`:

```text
refgraph Check — Demo — Local-First Collaborative Apps
┌──────────────────────────────────────┬─────────────┐
│ Metric                               │       Count │
├──────────────────────────────────────┼─────────────┤
│ Verified Papers (Core / Tier-2)      │ 10 (10 / 0) │
│ Aligned Papers (Linked to Gap or RO) │           9 │
│ Orphan Papers (0 Gap & 0 RO links)   │           1 │
│ Missing Reading Notes                │           0 │
│ Research Gaps / Challenges / Themes  │  6 / 3 / 11 │
│ RQs / ROs                            │       3 / 3 │
│ Unresolved Citekeys                  │           0 │
└──────────────────────────────────────┴─────────────┘
Orphan papers: malavolta2020pwa
```

---

## Configuration (`refgraph.toml`)

`refgraph init` detects your workspace layout and generates `refgraph.toml`:

```toml
[project]
title = "My Thesis — Research Alignment"
output_dir = ".refgraph"
min_coverage_threshold = 3

[sources]
# bibtex, lockfile, and notes_dir are auto-inherited from refman.toml if present
bibtex = ["references.bib"]
# lockfile = "references.lock.json"
# notes_dir = "research/notes"
# matrix = "research/02-literature-matrix.md"
# alignment = "research/03-problem-alignment.md"

# Optional declarative entries for repositories without Markdown synthesis tables:
# [[themes]]
# id = "TH-offline"
# label = "Offline-First"
# papers = ["doe2024offline"]
#
# [[gaps]]
# id = "GAP-1"
# label = "Offline Recordkeeping Gap"
# papers = ["doe2024offline"]
#
# [[objectives]]
# id = "RO-1"
# label = "Design offline-first prototype"
# gaps = ["GAP-1"]
# papers = ["doe2024offline"]
```

---

## Commands Reference

| Command | Description |
| --- | --- |
| `refgraph init [--root DIR] [--force]` | Detect workspace layout and generate `refgraph.toml` |
| `refgraph build [--root DIR] [--out PATH] [--json PATH] [--include-excluded]` | Build the self-contained interactive HTML UI (and optional JSON graph) |
| `refgraph serve [--root DIR] [--port PORT] [--no-open] [--include-excluded]` | Build and serve the interactive UI on `127.0.0.1` |
| `refgraph check [--root DIR] [--min-coverage N] [--strict] [--include-excluded]` | Print Rich coverage, orphan, missing-note, and unresolved-citekey diagnostics |

---

## Development

```bash
git clone https://github.com/LostDocument/refgraph
cd refgraph
uv sync --dev
uv run ruff check .
uv run ruff format --check .
uv run mypy src tests scripts
uv run pytest -v
```

---

## License

MIT License — see [LICENSE](LICENSE).
