"""Build the normalized GraphDocument, similarity edges, coverage matrices, and diagnostics."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from refgraph.config import WorkspaceConfig
from refgraph.parsers import (
    _slugify,
    parse_bibtex,
    parse_literature_matrix,
    parse_lockfile,
    parse_paper_notes,
    parse_problem_alignment,
)
from refgraph.schema import (
    ConceptNode,
    Diagnostics,
    GraphDocument,
    GraphEdge,
    PaperNode,
    PaperSimilarityEdge,
)


def build_graph(
    config: WorkspaceConfig,
    *,
    include_excluded: bool = False,
) -> GraphDocument:
    """Parse all configured workspace sources and assemble the GraphDocument."""
    bib_entries: dict[str, dict[str, Any]] = {}
    for bib_path in config.bibtex_paths:
        bib_entries.update(parse_bibtex(bib_path))

    lock_entries = parse_lockfile(config.lockfile_path)
    notes = parse_paper_notes(config.notes_dir, config.root)
    matrix = parse_literature_matrix(config.matrix_path)
    alignment = parse_problem_alignment(config.alignment_path)

    # 1. Build canonical PaperNodes from union of BibTeX, Lockfile, and Notes
    all_keys: set[str] = set(bib_entries.keys()) | set(lock_entries.keys()) | set(notes.keys())
    papers_by_key: dict[str, PaperNode] = {}

    for key in sorted(all_keys):
        bib = bib_entries.get(key, {})
        lock = lock_entries.get(key, {})
        note = notes.get(key)

        scope = lock.get("scope") or ("verified" if key in bib_entries or note else "other")
        if not include_excluded and scope != "verified":
            continue

        tier = lock.get("tier") or "core"
        title = bib.get("title") or lock.get("title") or key
        year = bib.get("year") or lock.get("year")
        doi = bib.get("doi") or lock.get("doi") or ""
        url = lock.get("url") or bib.get("url") or (f"https://doi.org/{doi}" if doi else "")

        paper = PaperNode(
            id=key,
            citekey=key,
            title=title,
            authors=bib.get("authors", ""),
            year=year,
            venue=bib.get("venue", ""),
            doi=doi,
            url=url,
            scope=scope,
            tier=tier,
            paper_type=note.paper_type if note else "",
            context=note.context if note else "",
            themes=list(note.themes) if note else [],
            claims=list(note.claims) if note else [],
            gap_trigger=note.gap_trigger if note else "",
            has_note=note is not None,
            note_path=note.note_path if note else None,
        )
        papers_by_key[key] = paper

    papers = sorted(papers_by_key.values(), key=lambda p: (p.year or 9999, p.citekey))
    known_keys = set(papers_by_key.keys())

    concepts_by_id: dict[str, ConceptNode] = {}
    edges: list[GraphEdge] = []
    seen_edges: set[tuple[str, str, str]] = set()
    unresolved: list[dict[str, Any]] = []

    def add_edge(source: str, target: str, kind: str, weight: float = 1.0, label: str = "") -> None:
        sig = (source, target, kind)
        if sig not in seen_edges:
            seen_edges.add(sig)
            edges.append(
                GraphEdge(source=source, target=target, kind=kind, weight=weight, label=label)
            )

    def track_citekeys(
        citekeys: list[str], source_label: str, target_id: str, edge_kind: str
    ) -> None:
        for ck in citekeys:
            if ck in known_keys:
                add_edge(ck, target_id, edge_kind)
            else:
                unresolved.append(
                    {"citekey": ck, "referenced_in": source_label, "target": target_id}
                )

    # 2. Themes from paper notes + declarative TOML themes
    theme_id_by_norm: dict[str, str] = {}
    for raw_theme in config.declarative_themes:
        t_label = str(raw_theme.get("label") or raw_theme.get("id") or "").strip()
        if not t_label:
            continue
        t_id = str(raw_theme.get("id") or f"TH-{_slugify(t_label)}")
        theme_id_by_norm[t_label.lower()] = t_id
        concepts_by_id[t_id] = ConceptNode(
            id=t_id,
            kind="theme",
            label=t_label,
            short_label=t_label,
            description=str(raw_theme.get("description") or "").strip(),
        )
        raw_cites = raw_theme.get("papers", [])
        if isinstance(raw_cites, list):
            track_citekeys(
                [str(c) for c in raw_cites], "refgraph.toml:themes", t_id, "supports_theme"
            )

    for paper in papers:
        for theme_name in paper.themes:
            norm = theme_name.lower()
            existing_t_id = theme_id_by_norm.get(norm)
            if existing_t_id is None:
                theme_id = f"TH-{_slugify(theme_name)}"
                theme_id_by_norm[norm] = theme_id
                concepts_by_id[theme_id] = ConceptNode(
                    id=theme_id,
                    kind="theme",
                    label=theme_name,
                    short_label=theme_name,
                    description=f"Theme tagged in paper reading notes: {theme_name}",
                )
            else:
                theme_id = existing_t_id
            add_edge(paper.id, theme_id, "supports_theme")

    # 3. Challenges from 02-literature-matrix.md
    for ch in matrix.challenges:
        ch_id = ch["id"]
        concepts_by_id[ch_id] = ConceptNode(
            id=ch_id,
            kind="challenge",
            label=ch["label"],
            short_label=ch["short_label"],
            description=ch["description"],
        )
        track_citekeys(ch["citekeys"], "matrix:challenges", ch_id, "supports_challenge")

    # 4. Research Gaps from 02-literature-matrix.md + declarative TOML gaps
    for gap in matrix.gaps:
        g_id = gap["id"]
        concepts_by_id[g_id] = ConceptNode(
            id=g_id,
            kind="gap",
            label=gap["label"],
            short_label=gap["short_label"],
            description=gap["description"],
        )
        track_citekeys(gap["citekeys"], "matrix:gaps", g_id, "evidences_gap")

    for raw_gap in config.declarative_gaps:
        g_id = str(raw_gap.get("id") or "").strip()
        if not g_id:
            continue
        g_label = str(raw_gap.get("label") or g_id).strip()
        concepts_by_id[g_id] = ConceptNode(
            id=g_id,
            kind="gap",
            label=g_label,
            short_label=str(raw_gap.get("short_label") or g_id).strip(),
            description=str(raw_gap.get("description") or "").strip(),
        )
        raw_cites = raw_gap.get("papers", [])
        if isinstance(raw_cites, list):
            track_citekeys([str(c) for c in raw_cites], "refgraph.toml:gaps", g_id, "evidences_gap")

    # 5. Macro Gaps, RQs, and ROs from 03-problem-alignment.md
    for mg in alignment.macro_gaps:
        mg_id = mg["id"]
        concepts_by_id[mg_id] = ConceptNode(
            id=mg_id,
            kind="macro_gap",
            label=mg["label"],
            short_label=mg["short_label"],
            description=mg["description"],
        )
        track_citekeys(mg["citekeys"], "alignment:macro_gaps", mg_id, "evidences_gap")

    for rq in alignment.rqs:
        rq_id = rq["id"]
        concepts_by_id[rq_id] = ConceptNode(
            id=rq_id,
            kind="rq",
            label=rq["label"],
            short_label=rq["short_label"],
            description=rq["description"],
        )

    for ro in alignment.ros:
        ro_id = ro["id"]
        concepts_by_id[ro_id] = ConceptNode(
            id=ro_id,
            kind="ro",
            label=ro["label"],
            short_label=ro["short_label"],
            description=ro["description"],
            meta={"method": ro["method"], "metrics": ro["metrics"]},
        )

    for link in alignment.alignment_links:
        gap_id = link.get("gap_id")
        rq_id = link["rq_id"]
        ro_id = link["ro_id"]
        if gap_id and gap_id in concepts_by_id:
            add_edge(gap_id, rq_id, "addresses_gap")
        add_edge(rq_id, ro_id, "aligns_to_ro")
        track_citekeys(link.get("citekeys", []), f"alignment:{ro_id}", ro_id, "informs_ro")

    # 6. Declarative TOML objectives & custom edges
    for raw_obj in config.declarative_objectives:
        ro_id = str(raw_obj.get("id") or "").strip()
        if not ro_id:
            continue
        ro_label = str(raw_obj.get("label") or ro_id).strip()
        concepts_by_id[ro_id] = ConceptNode(
            id=ro_id,
            kind="ro",
            label=ro_label,
            short_label=str(raw_obj.get("short_label") or ro_id).strip(),
            description=str(raw_obj.get("description") or "").strip(),
        )
        for gid in raw_obj.get("gaps", []) or []:
            if str(gid) in concepts_by_id:
                add_edge(str(gid), ro_id, "aligns_to_ro")
        raw_cites = raw_obj.get("papers", [])
        if isinstance(raw_cites, list):
            track_citekeys(
                [str(c) for c in raw_cites], "refgraph.toml:objectives", ro_id, "informs_ro"
            )

    all_node_ids = known_keys | set(concepts_by_id.keys())
    for raw_edge in config.declarative_edges:
        src = str(raw_edge.get("source") or "").strip()
        dst = str(raw_edge.get("target") or "").strip()
        kind = str(raw_edge.get("kind") or "custom").strip()
        label = str(raw_edge.get("label") or "").strip()
        if src in all_node_ids and dst in all_node_ids:
            add_edge(src, dst, kind, label=label)

    # 7. Compute Paper-to-Paper similarity from shared Themes, Challenges, and Gaps
    paper_themes: dict[str, set[str]] = {p.id: set() for p in papers}
    paper_challenges: dict[str, set[str]] = {p.id: set() for p in papers}
    paper_gaps: dict[str, set[str]] = {p.id: set() for p in papers}
    paper_direct_ros: dict[str, set[str]] = {p.id: set() for p in papers}

    for edge in edges:
        if edge.source in known_keys:
            if edge.kind == "supports_theme":
                paper_themes[edge.source].add(edge.target)
            elif edge.kind == "supports_challenge":
                paper_challenges[edge.source].add(edge.target)
            elif edge.kind == "evidences_gap":
                paper_gaps[edge.source].add(edge.target)
            elif edge.kind == "informs_ro":
                paper_direct_ros[edge.source].add(edge.target)

    # Map each RO to its upstream gap IDs (RO <- RQ <- Gap, or RO <- Gap)
    ro_to_gaps: dict[str, set[str]] = {
        c.id: set() for c in concepts_by_id.values() if c.kind == "ro"
    }
    rq_to_gaps: dict[str, set[str]] = {
        c.id: set() for c in concepts_by_id.values() if c.kind == "rq"
    }
    for edge in edges:
        if (
            edge.target in rq_to_gaps
            and edge.source in concepts_by_id
            and concepts_by_id[edge.source].kind in {"gap", "macro_gap"}
        ):
            rq_to_gaps[edge.target].add(edge.source)
    for edge in edges:
        if edge.target in ro_to_gaps:
            if edge.source in rq_to_gaps:
                ro_to_gaps[edge.target].update(rq_to_gaps[edge.source])
            elif edge.source in concepts_by_id and concepts_by_id[edge.source].kind in {
                "gap",
                "macro_gap",
            }:
                ro_to_gaps[edge.target].add(edge.source)

    paper_similarity: list[PaperSimilarityEdge] = []
    for i in range(len(papers)):
        p1 = papers[i].id
        s1_all = paper_themes[p1] | paper_challenges[p1] | paper_gaps[p1]
        for j in range(i + 1, len(papers)):
            p2 = papers[j].id
            sh_th = sorted(concepts_by_id[t].label for t in (paper_themes[p1] & paper_themes[p2]))
            sh_ch = sorted(
                concepts_by_id[c].short_label for c in (paper_challenges[p1] & paper_challenges[p2])
            )
            sh_gp = sorted(concepts_by_id[g].short_label for g in (paper_gaps[p1] & paper_gaps[p2]))
            shared_count = len(sh_th) + len(sh_ch) + len(sh_gp)
            if shared_count > 0:
                s2_all = paper_themes[p2] | paper_challenges[p2] | paper_gaps[p2]
                union_len = len(s1_all | s2_all) or 1
                paper_similarity.append(
                    PaperSimilarityEdge(
                        source=p1,
                        target=p2,
                        shared_count=shared_count,
                        jaccard=round(shared_count / union_len, 3),
                        shared_themes=sh_th,
                        shared_challenges=sh_ch,
                        shared_gaps=sh_gp,
                    )
                )

    # 8. Build Coverage Matrices
    def _build_matrix(
        col_nodes: list[ConceptNode], membership: dict[str, set[str]]
    ) -> dict[str, Any]:
        cols = [
            {"id": c.id, "label": c.short_label or c.label, "full_label": c.label}
            for c in col_nodes
        ]
        rows = []
        for p in papers:
            row_vals = [1 if c.id in membership[p.id] else 0 for c in col_nodes]
            rows.append(
                {"id": p.id, "label": p.citekey, "year": p.year, "tier": p.tier, "values": row_vals}
            )
        return {"columns": cols, "rows": rows}

    gap_nodes = [c for c in concepts_by_id.values() if c.kind in {"gap", "macro_gap"}]
    challenge_nodes = [c for c in concepts_by_id.values() if c.kind == "challenge"]
    theme_nodes = sorted(
        [c for c in concepts_by_id.values() if c.kind == "theme"], key=lambda c: c.label.lower()
    )
    ro_nodes = [c for c in concepts_by_id.values() if c.kind == "ro"]

    # For RO matrix: 2 = direct method + gap-aligned, 1 = either, 0 = none
    ro_cols = [
        {"id": c.id, "label": c.short_label or c.label, "full_label": c.label} for c in ro_nodes
    ]
    ro_rows = []
    ro_paper_counts: dict[str, set[str]] = {c.id: set() for c in ro_nodes}
    paper_all_ros: dict[str, set[str]] = {p.id: set() for p in papers}
    for p in papers:
        vals: list[int] = []
        for ro_node in ro_nodes:
            is_direct = ro_node.id in paper_direct_ros[p.id]
            is_via_gap = bool(paper_gaps[p.id] & ro_to_gaps[ro_node.id])
            if is_direct and is_via_gap:
                score = 2
            elif is_direct or is_via_gap:
                score = 1
            else:
                score = 0
            vals.append(score)
            if score > 0:
                ro_paper_counts[ro_node.id].add(p.id)
                paper_all_ros[p.id].add(ro_node.id)
        ro_rows.append(
            {"id": p.id, "label": p.citekey, "year": p.year, "tier": p.tier, "values": vals}
        )

    matrices = {
        "gaps": _build_matrix(gap_nodes, paper_gaps),
        "challenges": _build_matrix(challenge_nodes, paper_challenges),
        "ros": {"columns": ro_cols, "rows": ro_rows},
        "themes": _build_matrix(theme_nodes, paper_themes),
    }

    # 9. Diagnostics
    orphan_papers = [p.id for p in papers if not paper_gaps[p.id] and not paper_all_ros[p.id]]
    papers_without_notes = [p.id for p in papers if not p.has_note]

    gap_counts: dict[str, int] = {g.id: 0 for g in gap_nodes}
    for p in papers:
        for gid in paper_gaps[p.id]:
            if gid in gap_counts:
                gap_counts[gid] += 1

    thin_gaps = [
        {"id": g.id, "label": g.label, "paper_count": gap_counts[g.id]}
        for g in gap_nodes
        if gap_counts[g.id] < config.min_coverage_threshold
    ]
    thin_objectives = [
        {"id": ro.id, "label": ro.label, "paper_count": len(ro_paper_counts[ro.id])}
        for ro in ro_nodes
        if len(ro_paper_counts[ro.id]) < config.min_coverage_threshold
    ]

    summary = {
        "total_papers": len(papers),
        "core_papers": sum(1 for p in papers if p.tier == "core"),
        "tier2_papers": sum(1 for p in papers if p.tier != "core"),
        "linked_papers": len(papers) - len(orphan_papers),
        "orphan_papers": len(orphan_papers),
        "themes": len(theme_nodes),
        "challenges": len(challenge_nodes),
        "gaps": len(gap_nodes),
        "rqs": sum(1 for c in concepts_by_id.values() if c.kind == "rq"),
        "ros": len(ro_nodes),
        "edges": len(edges),
        "paper_similarity_edges": len(paper_similarity),
    }

    diagnostics = Diagnostics(
        orphan_papers=orphan_papers,
        papers_without_notes=papers_without_notes,
        thin_gaps=thin_gaps,
        thin_objectives=thin_objectives,
        unresolved_citekeys=unresolved,
        min_coverage_threshold=config.min_coverage_threshold,
        summary=summary,
    )

    concepts_ordered = list(concepts_by_id.values())
    return GraphDocument(
        schema_version=1,
        generated_at=datetime.now(UTC).astimezone().isoformat(timespec="seconds"),
        title=config.title,
        papers=papers,
        concepts=concepts_ordered,
        edges=edges,
        paper_similarity=paper_similarity,
        matrices=matrices,
        diagnostics=diagnostics,
    )
