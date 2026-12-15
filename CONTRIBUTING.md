# Contributing to `refgraph`

Contributions, bug reports, and feature ideas are welcome!

## Development Setup

1. Install [`uv`](https://docs.astral.sh/uv/).
2. Clone the repository and sync dev dependencies:
   ```bash
   git clone https://github.com/LostDocument/refgraph
   cd refgraph
   uv sync --dev
   ```
3. (Optional) Install `pre-commit` hooks to run checks automatically before each commit:
   ```bash
   uv run pre-commit install
   ```
4. Run linting, formatting, type checks, tests (with coverage), and security audit before opening a pull request:
   ```bash
   uv run ruff check .
   uv run ruff format --check .
   uv run mypy src tests scripts
   uv run pytest -v
   uv run pip-audit
   ```

## Guidelines

- Keep the generated HTML UI 100% offline-capable (no external CDN dependencies or build step).
- Keep all automated tests offline and deterministic.
- Follow standard Python typing and `ruff` formatting rules.
