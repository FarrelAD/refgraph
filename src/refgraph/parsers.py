"""Parsers for BibTeX, refman lockfile, paper notes, literature matrix, and alignment files."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

# Matches standard lowercase citekeys like satria2024indonesia, bartling2022ux, etc.
CITEKEY_PATTERN = re.compile(r"`([a-z][a-z0-9_-]*\d{4}[a-z0-9_-]*)`")
PARENCITE_PATTERN = re.compile(r"\\(?:paren|text)?cite\{([^}]+)\}")


def _clean_md(text: str) -> str:
    """Remove lightweight Markdown emphasis while keeping readable text."""
    text = text.strip()
    text = re.sub(r"\*{1,3}([^*]+)\*{1,3}", r"\1", text)
    text = re.sub(r"`([^`]+)`", r"\1", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def _extract_citekeys(text: str) -> list[str]:
    """Extract unique citekeys from backticked tokens or LaTeX cite commands, preserving order."""
    seen: set[str] = set()
    ordered: list[str] = []
    for match in CITEKEY_PATTERN.finditer(text):
        key = match.group(1).strip()
        if key not in seen:
            seen.add(key)
            ordered.append(key)
    for match in PARENCITE_PATTERN.finditer(text):
        for raw_key in match.group(1).split(","):
            key = raw_key.strip()
            if key and key not in seen:
                seen.add(key)
                ordered.append(key)
    return ordered


def _slugify(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    return slug or "item"


def _parse_markdown_tables(text: str) -> list[tuple[list[str], list[list[str]]]]:
    """Parse all pipe-delimited Markdown tables into (headers, rows)."""
    lines = text.splitlines()
    tables: list[tuple[list[str], list[list[str]]]] = []
    i = 0
    while i < len(lines) - 1:
        line = lines[i].strip()
        next_line = lines[i + 1].strip()
        if (
            line.startswith("|")
            and next_line.startswith("|")
            and re.match(r"^\|[\s:\-|]+\|$", next_line)
        ):
            headers = [cell.strip() for cell in line.strip("|").split("|")]
            i += 2
            rows: list[list[str]] = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                row_line = lines[i].strip()
                cells = [cell.strip() for cell in row_line.strip("|").split("|")]
                if len(cells) >= len(headers):
                    rows.append(cells[: len(headers)])
                elif cells:
                    cells.extend([""] * (len(headers) - len(cells)))
                    rows.append(cells)
                i += 1
            tables.append((headers, rows))
        else:
            i += 1
    return tables


# ---------------------------------------------------------------------------
# BibTeX Parser
# ---------------------------------------------------------------------------


def _clean_bib_value(raw: str) -> str:
    val = raw.strip()
    if (val.startswith("{") and val.endswith("}")) or (val.startswith('"') and val.endswith('"')):
        val = val[1:-1]
    # Remove outer double braces like {{Title}}
    while val.startswith("{") and val.endswith("}"):
        val = val[1:-1]
    val = re.sub(r"\s+", " ", val)
    return val.strip()


def parse_bibtex(path: Path) -> dict[str, dict[str, Any]]:
    """Parse a BibTeX file into {citekey: metadata}."""
    if not path.exists():
        return {}
    content = path.read_text(encoding="utf-8", errors="replace")
    entries: dict[str, dict[str, Any]] = {}

    entry_start = re.compile(r"@([a-zA-Z]+)\s*\{\s*([^,\s]+)\s*,")
    pos = 0
    while True:
        m = entry_start.search(content, pos)
        if not m:
            break
        entry_type = m.group(1).lower()
        citekey = m.group(2).strip()
        if entry_type in {"comment", "preamble", "string"}:
            pos = m.end()
            continue

        # Walk balanced braces to find entry end
        depth = 1
        idx = m.end()
        while idx < len(content) and depth > 0:
            ch = content[idx]
            if ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
            idx += 1
        body = content[m.end() : idx - 1]
        pos = idx

        fields: dict[str, str] = {}
        f_idx = 0
        while f_idx < len(body):
            fm = re.search(r"([a-zA-Z_][a-zA-Z0-9_-]*)\s*=\s*", body[f_idx:])
            if not fm:
                break
            fname = fm.group(1).lower()
            v_start = f_idx + fm.end()
            while v_start < len(body) and body[v_start].isspace():
                v_start += 1
            if v_start >= len(body):
                break

            if body[v_start] == "{":
                v_depth = 1
                v_end = v_start + 1
                while v_end < len(body) and v_depth > 0:
                    if body[v_end] == "{":
                        v_depth += 1
                    elif body[v_end] == "}":
                        v_depth -= 1
                    v_end += 1
                raw_val = body[v_start:v_end]
                f_idx = v_end
            elif body[v_start] == '"':
                v_end = v_start + 1
                while v_end < len(body):
                    if body[v_end] == '"' and body[v_end - 1] != "\\":
                        v_end += 1
                        break
                    v_end += 1
                raw_val = body[v_start:v_end]
                f_idx = v_end
            else:
                comma = body.find(",", v_start)
                v_end = comma if comma != -1 else len(body)
                raw_val = body[v_start:v_end]
                f_idx = v_end + 1

            fields[fname] = _clean_bib_value(raw_val)

        year_int: int | None = None
        if "year" in fields:
            ym = re.search(r"\d{4}", fields["year"])
            if ym:
                year_int = int(ym.group(0))

        venue = fields.get("journal") or fields.get("booktitle") or fields.get("publisher") or ""
        entries[citekey] = {
            "citekey": citekey,
            "entry_type": entry_type,
            "title": fields.get("title", citekey),
            "authors": fields.get("author", ""),
            "year": year_int,
            "venue": venue,
            "doi": fields.get("doi", ""),
            "url": fields.get("url", ""),
        }
    return entries


# ---------------------------------------------------------------------------
# refman Lockfile Parser
# ---------------------------------------------------------------------------


def parse_lockfile(path: Path | None) -> dict[str, dict[str, Any]]:
    """Parse references.lock.json into {citekey: lock_entry}."""
    if path is None or not path.exists():
        return {}
    data = json.loads(path.read_text(encoding="utf-8"))
    raw_entries = data.get("entries", []) if isinstance(data, dict) else []
    result: dict[str, dict[str, Any]] = {}
    for item in raw_entries:
        if not isinstance(item, dict):
            continue
        key = str(item.get("citekey") or "").strip()
        if not key:
            continue
        raw_sources = item.get("sources")
        sources = raw_sources if isinstance(raw_sources, dict) else {}
        url = sources.get("landing_url") or sources.get("oa_url") or sources.get("direct_url") or ""
        result[key] = {
            "citekey": key,
            "scope": str(item.get("scope") or "verified").strip().lower(),
            "tier": str(item.get("tier") or "core").strip().lower(),
            "title": str(item.get("title") or "").strip(),
            "year": item.get("year") if isinstance(item.get("year"), int) else None,
            "doi": str(item.get("doi") or "").strip(),
            "url": str(url).strip(),
            "filename": str(item.get("filename") or "").strip(),
        }
    return result


# ---------------------------------------------------------------------------
# Paper Notes Parser
# ---------------------------------------------------------------------------


@dataclass
class ParsedNote:
    citekey: str
    note_path: str
    paper_type: str = ""
    context: str = ""
    themes: list[str] = field(default_factory=list)
    claims: list[str] = field(default_factory=list)
    gap_trigger: str = ""


def _parse_yaml_frontmatter(text: str) -> dict[str, Any]:
    """Parse lightweight YAML frontmatter (`--- ... ---`) without external dependencies."""
    if not text.startswith("---"):
        return {}
    m = re.match(r"^---\s*\n(.*?)\n---\s*(?:\n|$)", text, re.DOTALL)
    if not m:
        return {}
    block = m.group(1)
    data: dict[str, Any] = {}
    lines = block.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        kv = re.match(r"^([a-zA-Z_][a-zA-Z0-9_-]*)\s*:\s*(.*)$", line)
        if not kv:
            i += 1
            continue
        key = kv.group(1).lower()
        val = kv.group(2).strip()
        if val.startswith("[") and val.endswith("]"):
            inner = val[1:-1].strip()
            data[key] = [
                item.strip().strip("\"'") for item in inner.split(",") if item.strip().strip("\"'")
            ]
            i += 1
        elif val == "":
            items: list[str] = []
            i += 1
            while i < len(lines) and re.match(r"^\s+-\s+", lines[i]):
                item = re.sub(r"^\s+-\s+", "", lines[i]).strip().strip("\"'")
                if item:
                    items.append(item)
                i += 1
            if items:
                data[key] = items
        else:
            data[key] = val.strip("\"'")
            i += 1
    return data


def _parse_paper_type(raw: str) -> str:
    checked = re.findall(r"\[[xX]\]\s*([^|\n]+)", raw)
    if checked:
        return ", ".join(_clean_md(item).strip("` ") for item in checked)
    return _clean_md(raw).strip("` ")


def _parse_themes(raw: str) -> list[str]:
    backticked = [m.strip() for m in re.findall(r"`([^`]+)`", raw) if m.strip()]
    if backticked:
        return backticked
    cleaned = _clean_md(raw).rstrip(".")
    return [part.strip() for part in cleaned.split(",") if part.strip()]


def parse_paper_notes(notes_dir: Path | None, repo_root: Path) -> dict[str, ParsedNote]:
    """Parse structured Markdown reading notes under notes_dir (YAML frontmatter or bullets)."""
    if notes_dir is None or not notes_dir.exists():
        return {}
    notes: dict[str, ParsedNote] = {}
    for md_file in sorted(notes_dir.glob("*.md")):
        if md_file.name.startswith("_") or md_file.name.lower() == "readme.md":
            continue
        text = md_file.read_text(encoding="utf-8", errors="replace")
        fm = _parse_yaml_frontmatter(text)
        citekey = str(fm.get("citekey") or md_file.stem).strip()

        paper_type = ""
        m_type = re.search(
            r"^\s*-\s*\*\*Paper Type\*\*\s*:\s*(.+)$", text, re.MULTILINE | re.IGNORECASE
        )
        if m_type:
            paper_type = _parse_paper_type(m_type.group(1))
        elif fm.get("paper_type") or fm.get("type"):
            paper_type = _clean_md(str(fm.get("paper_type") or fm.get("type")))

        context = ""
        m_ctx = re.search(
            r"^\s*-\s*\*\*Geographic\s*/\s*Domain Context\*\*\s*:\s*(.+)$",
            text,
            re.MULTILINE | re.IGNORECASE,
        )
        if m_ctx:
            context = _clean_md(m_ctx.group(1))
        elif fm.get("context"):
            context = _clean_md(str(fm.get("context")))

        themes: list[str] = []
        m_themes = re.search(
            r"^\s*-\s*\*\*Themes Supported\*\*\s*:\s*(.+)$", text, re.MULTILINE | re.IGNORECASE
        )
        if m_themes:
            themes = _parse_themes(m_themes.group(1))
        elif fm.get("themes") or fm.get("tags"):
            raw_t = fm.get("themes") or fm.get("tags")
            if isinstance(raw_t, list):
                themes = [str(item).strip() for item in raw_t if str(item).strip()]
            elif isinstance(raw_t, str):
                themes = _parse_themes(raw_t)

        claims: list[str] = []
        m_claims = re.search(
            r"^\s*-\s*\*\*Claims We Can Cite[^\n]*\*\*\s*:\s*\n((?:\s{2,}-\s+.+\n?)+)",
            text,
            re.MULTILINE | re.IGNORECASE,
        )
        if m_claims:
            for line in m_claims.group(1).splitlines():
                stripped = re.sub(r"^\s*-\s*", "", line).strip()
                if stripped:
                    claims.append(_clean_md(stripped))
        elif isinstance(fm.get("claims"), list):
            claims = [_clean_md(str(item)) for item in fm["claims"] if str(item).strip()]

        gap_trigger = ""
        m_gap = re.search(
            r"^\s*-\s*\*\*Critical Reflection\s*/\s*Gap Trigger\*\*\s*:\s*(.+)$",
            text,
            re.MULTILINE | re.IGNORECASE,
        )
        if m_gap:
            gap_trigger = _clean_md(m_gap.group(1))
        elif fm.get("gap_trigger"):
            gap_trigger = _clean_md(str(fm.get("gap_trigger")))

        try:
            rel_path = md_file.relative_to(repo_root).as_posix()
        except ValueError:
            rel_path = md_file.as_posix()

        notes[citekey] = ParsedNote(
            citekey=citekey,
            note_path=rel_path,
            paper_type=paper_type,
            context=context,
            themes=themes,
            claims=claims,
            gap_trigger=gap_trigger,
        )
    return notes


# ---------------------------------------------------------------------------
# Literature Matrix Parser (Challenges & Confirmed Research Gaps)
# ---------------------------------------------------------------------------


@dataclass
class ParsedMatrix:
    challenges: list[dict[str, Any]] = field(default_factory=list)
    gaps: list[dict[str, Any]] = field(default_factory=list)


def parse_literature_matrix(path: Path | None) -> ParsedMatrix:
    """Extract Recurring Challenges and Confirmed Research Gaps from 02-literature-matrix.md."""
    result = ParsedMatrix()
    if path is None or not path.exists():
        return result
    text = path.read_text(encoding="utf-8", errors="replace")
    tables = _parse_markdown_tables(text)

    for headers, rows in tables:
        norm_headers = [h.lower() for h in headers]

        # Recurring Challenges table
        if any("challenge" in h for h in norm_headers) and any("paper" in h for h in norm_headers):
            dim_idx = next(i for i, h in enumerate(norm_headers) if "challenge" in h)
            pap_idx = next(i for i, h in enumerate(norm_headers) if "paper" in h)
            ev_idx = next((i for i, h in enumerate(norm_headers) if "evidence" in h), None)
            for idx, row in enumerate(rows, start=1):
                raw_label = _clean_md(row[dim_idx])
                clean_label = re.sub(r"^\d+\.\s*", "", raw_label).strip()
                citekeys = _extract_citekeys(row[pap_idx])
                evidence = _clean_md(row[ev_idx]) if ev_idx is not None else ""
                if clean_label:
                    suffix = "..." if len(clean_label) > 42 else ""
                    result.challenges.append(
                        {
                            "id": f"CH-{idx}",
                            "label": clean_label,
                            "short_label": f"CH-{idx}: {clean_label[:42]}{suffix}",
                            "description": evidence,
                            "citekeys": citekeys,
                        }
                    )

        # Confirmed Research Gaps table
        elif any("gap id" in h for h in norm_headers) and any(
            "evidence" in h for h in norm_headers
        ):
            id_idx = next(i for i, h in enumerate(norm_headers) if "gap id" in h)
            stmt_idx = next(
                (
                    i
                    for i, h in enumerate(norm_headers)
                    if "statement" in h or ("gap" in h and i != id_idx)
                ),
                1,
            )
            ev_idx = next(i for i, h in enumerate(norm_headers) if "evidence" in h)
            for row in rows:
                gap_id = _clean_md(row[id_idx]).upper()
                raw_stmt = row[stmt_idx]
                bold_title = re.search(r"\*\*([^*]+)\*\*", raw_stmt)
                short_title = (
                    _clean_md(bold_title.group(1)).rstrip(":")
                    if bold_title
                    else _clean_md(raw_stmt)[:60]
                )
                full_desc = _clean_md(raw_stmt)
                citekeys = _extract_citekeys(row[ev_idx])
                if not citekeys:
                    citekeys = _extract_citekeys(raw_stmt)
                if gap_id:
                    result.gaps.append(
                        {
                            "id": gap_id,
                            "label": f"{gap_id}: {short_title}",
                            "short_label": gap_id,
                            "description": full_desc,
                            "citekeys": citekeys,
                        }
                    )
    return result


# ---------------------------------------------------------------------------
# Problem Alignment Parser (Macro Gaps, RQs, ROs)
# ---------------------------------------------------------------------------


@dataclass
class ParsedAlignment:
    macro_gaps: list[dict[str, Any]] = field(default_factory=list)
    rqs: list[dict[str, Any]] = field(default_factory=list)
    ros: list[dict[str, Any]] = field(default_factory=list)
    alignment_links: list[dict[str, Any]] = field(default_factory=list)


def parse_problem_alignment(path: Path | None) -> ParsedAlignment:
    """Extract macro gap typology and 1-to-1 Gap -> RQ -> RO matrix from 03-problem-alignment.md."""
    result = ParsedAlignment()
    if path is None or not path.exists():
        return result
    text = path.read_text(encoding="utf-8", errors="replace")

    # 1. Parse numbered macro gap items like: 1. ***Practical Gap***: ... (`key1`, `key2`)
    macro_pattern = re.compile(
        r"^\s*\d+\.\s*\*{2,3}([^*\n]+?Gap[^*\n]*?)\*{2,3}\s*:\s*(.+)$",
        re.MULTILINE | re.IGNORECASE,
    )
    macro_by_norm: dict[str, str] = {}
    for m in macro_pattern.finditer(text):
        label = _clean_md(m.group(1))
        desc = _clean_md(m.group(2))
        citekeys = _extract_citekeys(m.group(2))
        node_id = f"MGAP-{_slugify(label)}"
        macro_by_norm[label.lower()] = node_id
        result.macro_gaps.append(
            {
                "id": node_id,
                "label": label,
                "short_label": label,
                "description": desc,
                "citekeys": citekeys,
            }
        )

    # 2. Parse 1-to-1 Alignment Matrix table
    tables = _parse_markdown_tables(text)
    for headers, rows in tables:
        norm_headers = [h.lower() for h in headers]
        has_rq = any("rq" in h or "research question" in h or "rumusan" in h for h in norm_headers)
        has_ro = any("ro" in h or "research objective" in h or "tujuan" in h for h in norm_headers)
        if not (has_rq and has_ro):
            continue

        id_idx = next((i for i, h in enumerate(norm_headers) if h == "id"), 0)
        gap_idx = next((i for i, h in enumerate(norm_headers) if "celah" in h or "gap" in h), None)
        rq_idx = next(
            i
            for i, h in enumerate(norm_headers)
            if "rq" in h or "research question" in h or "rumusan" in h
        )
        ro_idx = next(
            i
            for i, h in enumerate(norm_headers)
            if "ro" in h or "research objective" in h or "tujuan" in h
        )
        method_idx = next(
            (
                i
                for i, h in enumerate(norm_headers)
                if "metode" in h or "method" in h or "artefak" in h
            ),
            None,
        )
        metric_idx = next(
            (
                i
                for i, h in enumerate(norm_headers)
                if "metrik" in h or "metric" in h or "target" in h
            ),
            None,
        )

        for idx, row in enumerate(rows, start=1):
            raw_id = _clean_md(row[id_idx]) or str(idx)
            rq_id = f"RQ-{raw_id}"
            ro_id = f"RO-{raw_id}"
            rq_text = _clean_md(row[rq_idx])
            ro_text = _clean_md(row[ro_idx])
            method_text = _clean_md(row[method_idx]) if method_idx is not None else ""
            metric_text = _clean_md(row[metric_idx]) if metric_idx is not None else ""

            method_citekeys: list[str] = []
            if method_idx is not None:
                method_citekeys.extend(_extract_citekeys(row[method_idx]))
            if metric_idx is not None:
                for ck in _extract_citekeys(row[metric_idx]):
                    if ck not in method_citekeys:
                        method_citekeys.append(ck)

            gap_ref_id: str | None = None
            if gap_idx is not None:
                gap_cell = _clean_md(row[gap_idx])
                gap_ref_id = macro_by_norm.get(gap_cell.lower())
                if gap_ref_id is None and gap_cell:
                    # Try partial match against macro gaps
                    for norm_name, mid in macro_by_norm.items():
                        if gap_cell.lower() in norm_name or norm_name in gap_cell.lower():
                            gap_ref_id = mid
                            break

            result.rqs.append(
                {
                    "id": rq_id,
                    "label": f"{rq_id}: {rq_text[:72]}{'...' if len(rq_text) > 72 else ''}",
                    "short_label": rq_id,
                    "description": rq_text,
                    "gap_id": gap_ref_id,
                }
            )
            result.ros.append(
                {
                    "id": ro_id,
                    "label": f"{ro_id}: {ro_text[:72]}{'...' if len(ro_text) > 72 else ''}",
                    "short_label": ro_id,
                    "description": ro_text,
                    "method": method_text,
                    "metrics": metric_text,
                    "citekeys": method_citekeys,
                }
            )
            result.alignment_links.append(
                {
                    "gap_id": gap_ref_id,
                    "rq_id": rq_id,
                    "ro_id": ro_id,
                    "citekeys": method_citekeys,
                }
            )
    return result
