"""Workspace discovery, layout detection, and hybrid refgraph.toml + refman.toml config."""

from __future__ import annotations

import tomllib
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

COMMON_BIB_PATHS = (
    "references.bib",
    "document/references.bib",
    "bibliography.bib",
    "refs.bib",
)
COMMON_NOTES_DIRS = (
    "research/notes",
    "notes",
    "literature/notes",
)
COMMON_MATRIX_PATHS = (
    "research/02-literature-matrix.md",
    "research/literature-matrix.md",
    "literature-matrix.md",
)
COMMON_ALIGNMENT_PATHS = (
    "research/03-problem-alignment.md",
    "research/problem-alignment.md",
    "problem-alignment.md",
)


@dataclass(frozen=True)
class WorkspaceConfig:
    root: Path
    title: str
    output_dir: Path
    min_coverage_threshold: int
    bibtex_paths: list[Path]
    lockfile_path: Path | None
    notes_dir: Path | None
    matrix_path: Path | None
    alignment_path: Path | None
    declarative_themes: list[dict[str, Any]] = field(default_factory=list)
    declarative_gaps: list[dict[str, Any]] = field(default_factory=list)
    declarative_objectives: list[dict[str, Any]] = field(default_factory=list)
    declarative_edges: list[dict[str, Any]] = field(default_factory=list)


def find_repo_root(start: Path | None = None) -> Path:
    """Walk upward from start (or cwd) to locate the research workspace root."""
    current = (start or Path.cwd()).resolve()
    markers = (
        "refgraph.toml",
        "refman.toml",
        "references.lock.json",
    )
    for candidate in (current, *current.parents):
        if any((candidate / marker).exists() for marker in markers):
            return candidate
        if any((candidate / bib).exists() for bib in COMMON_BIB_PATHS):
            return candidate
    for candidate in (current, *current.parents):
        if (candidate / ".git").exists():
            return candidate
    return current


def _first_existing(root: Path, candidates: tuple[str, ...]) -> str | None:
    for rel in candidates:
        if (root / rel).exists():
            return rel
    return None


def detect_workspace_layout(root: Path) -> dict[str, Any]:
    """Inspect a repository directory and suggest paths for refgraph.toml."""
    resolved = root.resolve()
    has_refman = (resolved / "refman.toml").exists()
    bibtex = [rel for rel in COMMON_BIB_PATHS if (resolved / rel).exists()]
    lockfile = "references.lock.json" if (resolved / "references.lock.json").exists() else None
    notes_dir = _first_existing(resolved, COMMON_NOTES_DIRS)
    matrix = _first_existing(resolved, COMMON_MATRIX_PATHS)
    alignment = _first_existing(resolved, COMMON_ALIGNMENT_PATHS)
    return {
        "title": resolved.name,
        "has_refman": has_refman,
        "bibtex": bibtex or ["references.bib"],
        "lockfile": lockfile,
        "notes_dir": notes_dir,
        "matrix": matrix,
        "alignment": alignment,
    }


def _resolve_path(root: Path, raw: str | None) -> Path | None:
    if not raw or not raw.strip():
        return None
    p = Path(raw.strip())
    return p if p.is_absolute() else (root / p)


def _read_toml(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    with path.open("rb") as handle:
        data = tomllib.load(handle)
    return data if isinstance(data, dict) else {}


def _as_dict(value: Any) -> dict[str, Any]:
    return value if isinstance(value, dict) else {}


def _as_list_of_dicts(value: Any) -> list[dict[str, Any]]:
    if not isinstance(value, list):
        return []
    return [item for item in value if isinstance(item, dict)]


def load_workspace_config(
    root: Path | None = None,
    config_file: Path | None = None,
) -> WorkspaceConfig:
    """Load refgraph configuration, automatically inheriting paths from refman.toml."""
    if root is not None:
        repo_root = root.resolve()
    elif config_file is not None:
        repo_root = config_file.resolve().parent
    else:
        repo_root = find_repo_root().resolve()

    refman_data = _read_toml(repo_root / "refman.toml")
    refgraph_path = (
        config_file.resolve() if config_file is not None else (repo_root / "refgraph.toml")
    )
    refgraph_data = _read_toml(refgraph_path)

    rm_project = _as_dict(refman_data.get("project"))
    rm_sources = _as_dict(refman_data.get("sources"))
    rg_project = _as_dict(refgraph_data.get("project"))
    rg_sources = _as_dict(refgraph_data.get("sources"))

    title = str(rg_project.get("title") or repo_root.name).strip()
    output_dir_raw = str(rg_project.get("output_dir") or ".refgraph").strip()
    output_dir = _resolve_path(repo_root, output_dir_raw) or (repo_root / ".refgraph")

    min_cov_raw = rg_project.get("min_coverage_threshold", 3)
    min_coverage_threshold = (
        int(min_cov_raw) if isinstance(min_cov_raw, int) and min_cov_raw >= 1 else 3
    )

    # BibTeX sources: refgraph.toml > refman.toml > auto-detected common paths
    default_bibs = [rel for rel in COMMON_BIB_PATHS if (repo_root / rel).exists()] or [
        "document/references.bib"
    ]
    raw_bibs: Any = rg_sources.get("bibtex", rm_sources.get("bibtex", default_bibs))
    if isinstance(raw_bibs, str):
        raw_bibs = [raw_bibs]
    bibtex_paths: list[Path] = []
    if isinstance(raw_bibs, list):
        for item in raw_bibs:
            if isinstance(item, str):
                resolved = _resolve_path(repo_root, item)
                if resolved is not None:
                    bibtex_paths.append(resolved)

    # Lockfile: refgraph.toml > refman.toml > references.lock.json (if present)
    default_lock = "references.lock.json" if (repo_root / "references.lock.json").exists() else None
    lockfile_raw = rg_sources.get("lockfile", rm_project.get("lockfile", default_lock))
    lockfile_path = _resolve_path(
        repo_root, lockfile_raw if isinstance(lockfile_raw, str) else None
    )

    # Notes dir: refgraph.toml > refman.toml > auto-detected common dirs
    default_notes = _first_existing(repo_root, COMMON_NOTES_DIRS)
    notes_raw = rg_sources.get("notes_dir", rm_sources.get("notes_dir", default_notes))
    notes_dir = _resolve_path(repo_root, notes_raw if isinstance(notes_raw, str) else None)

    # Matrix & Alignment markdown files
    default_matrix = _first_existing(repo_root, COMMON_MATRIX_PATHS)
    matrix_raw = rg_sources.get("matrix", default_matrix)
    matrix_path = _resolve_path(repo_root, matrix_raw if isinstance(matrix_raw, str) else None)

    default_alignment = _first_existing(repo_root, COMMON_ALIGNMENT_PATHS)
    alignment_raw = rg_sources.get("alignment", default_alignment)
    alignment_path = _resolve_path(
        repo_root, alignment_raw if isinstance(alignment_raw, str) else None
    )

    return WorkspaceConfig(
        root=repo_root,
        title=title,
        output_dir=output_dir,
        min_coverage_threshold=min_coverage_threshold,
        bibtex_paths=bibtex_paths,
        lockfile_path=lockfile_path,
        notes_dir=notes_dir,
        matrix_path=matrix_path,
        alignment_path=alignment_path,
        declarative_themes=_as_list_of_dicts(refgraph_data.get("themes")),
        declarative_gaps=_as_list_of_dicts(refgraph_data.get("gaps")),
        declarative_objectives=_as_list_of_dicts(refgraph_data.get("objectives")),
        declarative_edges=_as_list_of_dicts(refgraph_data.get("edges")),
    )
