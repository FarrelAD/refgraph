# Changelog

All notable changes to `refgraph` are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.2.0] - 2026-12-12

### Added
- **Component-Based Preact Frontend (`frontend/`)**: Migrated the web graph UI to Preact + TypeScript + Vite (`vite-plugin-singlefile`), managed with `pnpm`, eliminating all `innerHTML` templating while still compiling into a single offline `src/refgraph/assets/template.html` (no Node.js required for Python users or CI).
- **Subtle Dot-Grid Graph Canvas**: Added a flat `20px × 20px` dot-grid backdrop on Alignment Graph and Paper Network canvases.
- **Inline Lucide-Style SVG Icons & Accessibility**: Added offline inline icons, ARIA tab/tooltip/button attributes, and visible blue focus rings.

### Changed
- **Light-Mode Flat UI Redesign**: Replaced the dark-mode default and gradients with a shadcn/ui-inspired flat light palette featuring blue (`#2563eb`) primary accents, segmented tabs, soft-tinted semantic badges, and refined KPI cards, heatmap matrix, and diagnostic boxes.
- **Removed Theme Toggle**: Simplified the UI to a single crisp light-mode appearance.
- **Standalone SVG Export**: `exportSvg()` now inlines resolved hex colors and the `#f8fafc` canvas background so exported SVGs render consistently outside the browser.

## [0.1.0] - 2026-12-12

### Added
- **CLI Commands**: `refgraph init`, `refgraph build`, `refgraph serve`, and `refgraph check` (with `--version`, `--root`, `--config`, `--include-excluded`, and `--strict` options).
- **Hybrid Workspace Ingestion**: Zero-config layout auto-detection, optional `refman.toml` inheritance (`bibtex`, `lockfile`, `notes_dir`), and portable declarative `refgraph.toml` tables (`[[themes]]`, `[[gaps]]`, `[[objectives]]`, `[[edges]]`).
- **Multi-Format Note Parsing**: Supports both Obsidian-style YAML frontmatter (`---`) and Markdown bullet metadata (`- **Key**: Value`), extracting paper type, context, themes, claims, and gap triggers.
- **Zero-CDN Interactive Offline HTML UI**: Single self-contained HTML file with three views — Alignment Graph (*Benang Merah*), Force-Directed Paper Network, and Coverage & Orphan Diagnostics Dashboard — plus SVG export.
- **Standalone Python-Free Binaries**: Automated PyInstaller `--onefile` release builds for Windows (`x86_64`), Linux (`x86_64`), macOS Apple Silicon (`arm64`), and macOS Intel (`x86_64`), with end-to-end smoke testing and `SHA256SUMS.txt`.
- **One-Line Installers**: Added `scripts/install.ps1` (Windows PowerShell) and `scripts/install.sh` (macOS & Linux).
- **Quality & CI Toolchain**: Strict `mypy`, `ruff` lint/format, `pytest-cov` branch coverage (`>= 70%`), `pip-audit`, `.pre-commit-config.yaml`, and GitHub Actions CI + release workflows.
