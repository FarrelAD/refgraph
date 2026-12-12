import type { ComponentChildren } from "preact";
import { useMemo } from "preact/hooks";
import type { GraphDocument, GraphNode, MatrixKind, MatrixSort } from "../types";
import { matchesSearch } from "../utils";

interface DashboardProps {
  active: boolean;
  doc: GraphDocument;
  allNodesById: Map<string, GraphNode>;
  matrixKind: MatrixKind;
  onMatrixKindChange: (kind: MatrixKind) => void;
  matrixSort: MatrixSort;
  onMatrixSortChange: (sort: MatrixSort) => void;
  search: string;
  onSelectNode: (id: string) => void;
}

export function Dashboard({
  active,
  doc,
  allNodesById,
  matrixKind,
  onMatrixKindChange,
  matrixSort,
  onMatrixSortChange,
  search,
  onSelectNode,
}: DashboardProps) {
  const sum = doc.diagnostics.summary;
  const linkedPct = sum.total_papers ? Math.round((sum.linked_papers / sum.total_papers) * 100) : 0;

  return (
    <section class={`view-panel${active ? " active" : ""}`}>
      <div class="dashboard-scroll">
        <div class="kpi-grid">
          <KpiCard
            label="Verified Papers"
            value={sum.total_papers}
            sub={`${sum.core_papers} core · ${sum.tier2_papers} tier-2`}
          />
          <KpiCard
            label="Aligned Papers"
            value={`${linkedPct}%`}
            sub={`${sum.linked_papers} of ${sum.total_papers} linked`}
            valueColor="var(--c-ro)"
          />
          <KpiCard
            label="Orphan Papers"
            value={sum.orphan_papers}
            sub="0 Gap & 0 RO links"
            valueColor={sum.orphan_papers ? "var(--c-gap)" : "var(--c-ro)"}
          />
          <KpiCard
            label="Research Gaps"
            value={sum.gaps}
            sub={`${sum.challenges} challenges · ${sum.themes} themes`}
            valueColor="var(--c-gap)"
          />
          <KpiCard
            label="Objectives (RO)"
            value={sum.ros}
            sub={`${sum.rqs} RQs · ${sum.edges} edges`}
            valueColor="var(--primary)"
          />
        </div>

        <div class="card">
          <div class="card-head">
            <div>
              <h2>Coverage Heatmap Matrix</h2>
              <p>Click any paper row, column header, or active cell to inspect details.</p>
            </div>
            <div class="toolbar-group">
              <select
                class="control"
                aria-label="Matrix type"
                value={matrixKind}
                onChange={(e) =>
                  onMatrixKindChange((e.currentTarget as HTMLSelectElement).value as MatrixKind)
                }
              >
                <option value="gaps">Papers × Research Gaps</option>
                <option value="challenges">Papers × Challenges</option>
                <option value="ros">Papers × Research Objectives (RO)</option>
                <option value="themes">Papers × Themes</option>
              </select>
              <select
                class="control"
                aria-label="Sort matrix"
                value={matrixSort}
                onChange={(e) =>
                  onMatrixSortChange((e.currentTarget as HTMLSelectElement).value as MatrixSort)
                }
              >
                <option value="year">Sort: Year</option>
                <option value="count">Sort: Link Count</option>
                <option value="alpha">Sort: Citekey</option>
              </select>
            </div>
          </div>
          <HeatmapMatrix
            doc={doc}
            allNodesById={allNodesById}
            matrixKind={matrixKind}
            matrixSort={matrixSort}
            search={search}
            onSelectNode={onSelectNode}
          />
        </div>

        <div class="card">
          <div class="card-head">
            <div>
              <h2>Workspace Health &amp; Orphan Diagnostics</h2>
              <p>
                Automated consistency checks across BibTeX entries, reading notes, matrix, and
                alignment tables.
              </p>
            </div>
          </div>
          <DiagnosticsGrid doc={doc} onSelectNode={onSelectNode} />
        </div>
      </div>
    </section>
  );
}

function KpiCard({
  label,
  value,
  sub,
  valueColor,
}: {
  label: string;
  value: string | number;
  sub: string;
  valueColor?: string;
}) {
  return (
    <div class="kpi-card">
      <div class="lbl">{label}</div>
      <div class="val" style={valueColor ? { color: valueColor } : undefined}>
        {value}
      </div>
      <div class="sub">{sub}</div>
    </div>
  );
}

function HeatmapMatrix({
  doc,
  allNodesById,
  matrixKind,
  matrixSort,
  search,
  onSelectNode,
}: {
  doc: GraphDocument;
  allNodesById: Map<string, GraphNode>;
  matrixKind: MatrixKind;
  matrixSort: MatrixSort;
  search: string;
  onSelectNode: (id: string) => void;
}) {
  const mat = doc.matrices[matrixKind];

  const rows = useMemo(() => {
    if (!mat) return [];
    const filtered = mat.rows.filter((r) => !search || matchesSearch(allNodesById.get(r.id), search));
    return [...filtered].sort((a, b) => {
      if (matrixSort === "count") {
        const ca = a.values.filter((v) => v > 0).length;
        const cb = b.values.filter((v) => v > 0).length;
        return cb - ca || (a.year ?? 9999) - (b.year ?? 9999);
      }
      if (matrixSort === "alpha") return a.label.localeCompare(b.label);
      return (a.year ?? 9999) - (b.year ?? 9999) || a.label.localeCompare(b.label);
    });
  }, [mat, allNodesById, matrixSort, search]);

  if (!mat || !mat.columns.length) {
    return (
      <p style={{ color: "var(--text-muted)", padding: "12px" }}>
        No items available for this matrix.
      </p>
    );
  }

  const colTotals = mat.columns.map((_, ci) =>
    rows.reduce((acc, r) => acc + (r.values[ci] > 0 ? 1 : 0), 0)
  );

  return (
    <div class="matrix-wrap">
      <table class="heatmap">
        <thead>
          <tr>
            <th style={{ textAlign: "left" }}>Paper</th>
            <th>Year</th>
            {mat.columns.map((c, ci) => (
              <th key={c.id} title={c.full_label} onClick={() => onSelectNode(c.id)}>
                {c.label}
                <br />
                <small style={{ color: "var(--text-muted)", fontWeight: 500 }}>
                  ({colTotals[ci]})
                </small>
              </th>
            ))}
            <th>Total</th>
          </tr>
        </thead>
        <tbody>
          {rows.map((r) => {
            const rowTotal = r.values.filter((v) => v > 0).length;
            return (
              <tr key={r.id}>
                <td class="row-label" onClick={() => onSelectNode(r.id)}>
                  {r.label}
                </td>
                <td>{r.year ?? "?"}</td>
                {r.values.map((v, ci) => {
                  const cls = v === 2 ? "cell-2" : v === 1 ? "cell-1" : "cell-0";
                  const sym = v === 2 ? "★" : v === 1 ? "●" : "·";
                  return (
                    <td
                      key={mat.columns[ci].id}
                      class={cls}
                      title={`${r.label} → ${mat.columns[ci].full_label}`}
                      onClick={() => onSelectNode(r.id)}
                    >
                      {sym}
                    </td>
                  );
                })}
                <td class="row-total">{rowTotal}</td>
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}

function DiagBox({
  title,
  count,
  children,
}: {
  title: string;
  count: number;
  children: ComponentChildren;
}) {
  return (
    <div class="diag-box">
      <div class="diag-box-head">
        <h3>{title}</h3>
        <span class={`diag-count ${count ? "warn" : "ok"}`}>{count}</span>
      </div>
      <div>{children}</div>
    </div>
  );
}

function DiagnosticsGrid({
  doc,
  onSelectNode,
}: {
  doc: GraphDocument;
  onSelectNode: (id: string) => void;
}) {
  const d = doc.diagnostics;

  return (
    <div class="diag-grid">
      <DiagBox title="Orphan References" count={d.orphan_papers.length}>
        {d.orphan_papers.length ? (
          d.orphan_papers.map((id) => (
            <span key={id} class="pill mono badge-gap clickable" onClick={() => onSelectNode(id)}>
              {id}
            </span>
          ))
        ) : (
          <span class="ok-text">All verified papers are linked to at least one Gap or RO.</span>
        )}
      </DiagBox>

      <DiagBox title="Missing Reading Notes" count={d.papers_without_notes.length}>
        {d.papers_without_notes.length ? (
          d.papers_without_notes.map((id) => (
            <span key={id} class="pill mono clickable" onClick={() => onSelectNode(id)}>
              {id}
            </span>
          ))
        ) : (
          <span class="ok-text">Every verified paper has a reading note.</span>
        )}
      </DiagBox>

      <DiagBox title={`Thin Gaps (< ${d.min_coverage_threshold} papers)`} count={d.thin_gaps.length}>
        {d.thin_gaps.length ? (
          d.thin_gaps.map((g) => (
            <div key={g.id} class="diag-item">
              <span class="pill mono badge-gap clickable" onClick={() => onSelectNode(g.id)}>
                {g.id}
              </span>{" "}
              {g.paper_count} paper(s)
            </div>
          ))
        ) : (
          <span class="ok-text">
            All gaps meet the ≥ {d.min_coverage_threshold} papers threshold.
          </span>
        )}
      </DiagBox>

      <DiagBox
        title={`Thin Objectives (< ${d.min_coverage_threshold} papers)`}
        count={d.thin_objectives.length}
      >
        {d.thin_objectives.length ? (
          d.thin_objectives.map((r) => (
            <div key={r.id} class="diag-item">
              <span class="pill mono badge-ro clickable" onClick={() => onSelectNode(r.id)}>
                {r.id}
              </span>{" "}
              {r.paper_count} paper(s)
            </div>
          ))
        ) : (
          <span class="ok-text">
            All objectives meet the ≥ {d.min_coverage_threshold} papers threshold.
          </span>
        )}
      </DiagBox>

      <DiagBox title="Unresolved Citekeys" count={d.unresolved_citekeys.length}>
        {d.unresolved_citekeys.length ? (
          d.unresolved_citekeys.map((u, idx) => (
            <div key={`${u.citekey}-${idx}`} class="diag-item">
              <code class="inline-path">{u.citekey}</code> in {u.referenced_in} ({u.target})
            </div>
          ))
        ) : (
          <span class="ok-text">Zero unresolved citekeys across all parsed files.</span>
        )}
      </DiagBox>
    </div>
  );
}
