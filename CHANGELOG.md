# Changelog

All notable changes to `refgraph` are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-12-12

### Added
- **CLI Commands**: `refgraph init`, `refgraph build`, `refgraph serve`, and `refgraph check` (with `--version`, `--root`, `--config`, `--include-excluded`, and `--strict` options).
- **Hybrid Workspace Ingestion**: Zero-config layout auto-detection, optional `refman.toml` inheritance (`bibtex`, `lockfile`, `notes_dir`), and portable declarative `refgraph.toml` tables (`[[themes]]`, `[[gaps]]`, `[[objectives]]`, `[[edges]]`).
- **Multi-Format Note Parsing**: Supports both Obsidian-style YAML frontmatter (`---`) and Markdown bullet metadata (`- **Key**: Value`), extracting paper type, context, themes, claims, and gap triggers.
- **Zero-CDN Interactive Offline HTML UI**: Single self-contained HTML file with three views — Alignment Graph (*Benang Merah*), Force-Directed Paper Network, and Coverage & Orphan Diagnostics Dashboard — plus SVG export.
- **Standalone Python-Free Binaries**: Automated PyInstaller `--onefile` release builds for Windows (`x86_64`), Linux (`x86_64`), macOS Apple Silicon (`arm64`), and macOS Intel (`x86_64`), with end-to-end smoke testing and `SHA256SUMS.txt`.
- **One-Line Installers**: Added `scripts/install.ps1` (Windows PowerShell) and `scripts/install.sh` (macOS & Linux).
- **Quality & CI Toolchain**: Strict `mypy`, `ruff` lint/format, `pytest-cov` branch coverage (`>= 70%`), `pip-audit`, `.pre-commit-config.yaml`, and GitHub Actions CI + release workflows.
