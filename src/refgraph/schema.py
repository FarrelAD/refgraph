"""Normalized data models for the refgraph knowledge graph and diagnostics."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass
class PaperNode:
    id: str  # citekey
    citekey: str
    title: str
    authors: str = ""
    year: int | None = None
    venue: str = ""
    doi: str = ""
    url: str = ""
    scope: str = "verified"
    tier: str = "core"
    paper_type: str = ""
    context: str = ""
    themes: list[str] = field(default_factory=list)
    claims: list[str] = field(default_factory=list)
    gap_trigger: str = ""
    has_note: bool = False
    note_path: str | None = None
    kind: str = "paper"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class ConceptNode:
    id: str
    kind: str  # "theme" | "challenge" | "gap" | "macro_gap" | "rq" | "ro"
    label: str
    short_label: str = ""
    description: str = ""
    meta: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class GraphEdge:
    source: str
    target: str
    # Edge kind: supports_theme | supports_challenge | evidences_gap
    #          | addresses_gap | aligns_to_ro | informs_ro | custom
    kind: str
    weight: float = 1.0
    label: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class PaperSimilarityEdge:
    source: str
    target: str
    shared_count: int
    jaccard: float
    shared_themes: list[str] = field(default_factory=list)
    shared_challenges: list[str] = field(default_factory=list)
    shared_gaps: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class Diagnostics:
    orphan_papers: list[str] = field(default_factory=list)
    papers_without_notes: list[str] = field(default_factory=list)
    thin_gaps: list[dict[str, Any]] = field(default_factory=list)
    thin_objectives: list[dict[str, Any]] = field(default_factory=list)
    unresolved_citekeys: list[dict[str, Any]] = field(default_factory=list)
    min_coverage_threshold: int = 3
    summary: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class GraphDocument:
    schema_version: int
    generated_at: str
    title: str
    papers: list[PaperNode]
    concepts: list[ConceptNode]
    edges: list[GraphEdge]
    paper_similarity: list[PaperSimilarityEdge]
    matrices: dict[str, dict[str, Any]]
    diagnostics: Diagnostics

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema_version": self.schema_version,
            "generated_at": self.generated_at,
            "title": self.title,
            "papers": [p.to_dict() for p in self.papers],
            "concepts": [c.to_dict() for c in self.concepts],
            "edges": [e.to_dict() for e in self.edges],
            "paper_similarity": [s.to_dict() for s in self.paper_similarity],
            "matrices": self.matrices,
            "diagnostics": self.diagnostics.to_dict(),
        }
