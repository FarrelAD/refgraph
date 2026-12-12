import { useEffect, useMemo } from "preact/hooks";
import { usePanZoom } from "../hooks/usePanZoom";
import type {
  AlignMidMode,
  AlignTierFilter,
  GraphDocument,
  GraphNode,
  PaperNode,
} from "../types";
import { NODE_COLOR, exportSvg, getConnectedLineage, matchesSearch } from "../utils";
import { CloseIcon, DownloadIcon, ResetIcon } from "./Icons";

interface AlignmentGraphProps {
  active: boolean;
  doc: GraphDocument;
  papersById: Map<string, PaperNode>;
  allNodesById: Map<string, GraphNode>;
  midMode: AlignMidMode;
  onMidModeChange: (mode: AlignMidMode) => void;
  tierFilter: AlignTierFilter;
  onTierFilterChange: (tier: AlignTierFilter) => void;
  selectedId: string | null;
  onSelectNode: (id: string) => void;
  onClearSelection: () => void;
  search: string;
  onShowTip: (e: MouseEvent, title: string, lines: string[]) => void;
  onHideTip: () => void;
}

interface Box {
  x: number;
  y: number;
  w: number;
  h: number;
  item: GraphNode;
}

export function AlignmentGraph({
  active,
  doc,
  papersById,
  allNodesById,
  midMode,
  onMidModeChange,
  tierFilter,
  onTierFilterChange,
  selectedId,
  onSelectNode,
  onClearSelection,
  search,
  onShowTip,
  onHideTip,
}: AlignmentGraphProps) {
  const { stageRef, svgRef, transform, onMouseDown, onWheel, fit } = usePanZoom();

  const layout = useMemo(() => {
    const papers = doc.papers.filter((p) => {
      if (tierFilter === "core") return p.tier === "core";
      if (tierFilter === "tier2") return p.tier !== "core";
      return true;
    });
    const paperIds = new Set(papers.map((p) => p.id));

    const midNodes =
      midMode === "challenge"
        ? doc.concepts.filter((c) => c.kind === "challenge")
        : midMode === "theme"
          ? doc.concepts.filter((c) => c.kind === "theme")
          : [];
    const gapNodes = doc.concepts.filter((c) => c.kind === "gap" || c.kind === "macro_gap");
    const rqNodes = doc.concepts.filter((c) => c.kind === "rq");
    const roNodes = doc.concepts.filter((c) => c.kind === "ro");

    const columns: Array<{ title: string; items: GraphNode[]; w: number }> = [
      { title: `Papers (${papers.length})`, items: papers, w: 205 },
      ...(midNodes.length
        ? [
            {
              title: `${midMode === "challenge" ? "Challenges" : "Themes"} (${midNodes.length})`,
              items: midNodes,
              w: 230,
            },
          ]
        : []),
      { title: `Research Gaps (${gapNodes.length})`, items: gapNodes, w: 220 },
      ...(rqNodes.length ? [{ title: `RQs (${rqNodes.length})`, items: rqNodes, w: 200 }] : []),
      ...(roNodes.length ? [{ title: `ROs (${roNodes.length})`, items: roNodes, w: 205 }] : []),
    ];

    const colGap = 92;
    const rowH = 36;
    const padY = 48;
    const maxRows = Math.max(...columns.map((c) => c.items.length), 1);
    const totalH = Math.max(540, maxRows * rowH + padY * 2);

    const pos = new Map<string, Box>();
    const headers: Array<{ title: string; x: number }> = [];
    let curX = 20;

    for (const col of columns) {
      headers.push({ title: col.title.toUpperCase(), x: curX });
      const spacing =
        col.items.length > 1 ? Math.max(rowH, (totalH - padY * 2) / col.items.length) : rowH;
      const startY = padY + (totalH - padY * 2 - spacing * (col.items.length - 1)) / 2;

      col.items.forEach((item, idx) => {
        const y = col.items.length === 1 ? totalH / 2 : startY + idx * spacing;
        pos.set(item.id, { x: curX, y, w: col.w, h: 28, item });
      });
      curX += col.w + colGap;
    }

    const edges = doc.edges.filter((e) => {
      if (!pos.has(e.source) || !pos.has(e.target)) return false;
      if (papersById.has(e.source) && !paperIds.has(e.source)) return false;
      return true;
    });

    return { pos, headers, edges, totalW: curX, totalH };
  }, [doc, midMode, tierFilter, papersById]);

  useEffect(() => {
    if (active) fit(layout.totalW, layout.totalH);
  }, [active, layout.totalW, layout.totalH, fit]);

  const hasSel = Boolean(selectedId && layout.pos.has(selectedId));
  const lineage = useMemo(
    () => (hasSel && selectedId ? getConnectedLineage(selectedId, layout.edges) : null),
    [hasSel, selectedId, layout.edges]
  );
  const hasQuery = Boolean(search);

  return (
    <section class={`view-panel${active ? " active" : ""}`}>
      <div class="toolbar">
        <div class="toolbar-group">
          <label for="align-mid-mode">Middle Layer</label>
          <select
            id="align-mid-mode"
            class="control"
            value={midMode}
            onChange={(e) =>
              onMidModeChange((e.currentTarget as HTMLSelectElement).value as AlignMidMode)
            }
          >
            <option value="challenge">Challenges (Literature Matrix)</option>
            <option value="theme">Themes (Reading Notes)</option>
            <option value="none">Direct (Papers → Gaps → RQ → RO)</option>
          </select>
        </div>
        <div class="toolbar-group">
          <label for="align-tier-filter">Tier</label>
          <select
            id="align-tier-filter"
            class="control"
            value={tierFilter}
            onChange={(e) =>
              onTierFilterChange((e.currentTarget as HTMLSelectElement).value as AlignTierFilter)
            }
          >
            <option value="all">All Verified</option>
            <option value="core">Core Only</option>
            <option value="tier2">Tier-2 Only</option>
          </select>
        </div>
        <span class="toolbar-sep" aria-hidden="true" />
        <div class="toolbar-group">
          <button class="btn sm" onClick={onClearSelection}>
            <CloseIcon size={12} />
            Clear
          </button>
          <button class="btn sm" onClick={() => fit(layout.totalW, layout.totalH)}>
            <ResetIcon />
            Reset Zoom
          </button>
          <button class="btn sm" onClick={() => exportSvg(svgRef.current, "refgraph-alignment.svg")}>
            <DownloadIcon />
            Export SVG
          </button>
        </div>
        <div class="legend">
          <span class="legend-item">
            <span class="dot" style={{ background: "var(--c-paper)" }} />
            Core Paper
          </span>
          <span class="legend-item">
            <span class="dot" style={{ background: "var(--c-tier2)" }} />
            Tier-2
          </span>
          <span class="legend-item">
            <span class="dot" style={{ background: "var(--c-challenge)" }} />
            Challenge/Theme
          </span>
          <span class="legend-item">
            <span class="dot" style={{ background: "var(--c-gap)" }} />
            Gap
          </span>
          <span class="legend-item">
            <span class="dot" style={{ background: "var(--c-rq)" }} />
            RQ
          </span>
          <span class="legend-item">
            <span class="dot" style={{ background: "var(--c-ro)" }} />
            RO
          </span>
        </div>
      </div>

      <div class="svg-stage" ref={stageRef} onMouseDown={onMouseDown} onWheel={onWheel}>
        <svg ref={svgRef} xmlns="http://www.w3.org/2000/svg">
          <g transform={transform}>
            {layout.headers.map((h) => (
              <text
                key={h.title}
                x={h.x}
                y={24}
                fill="var(--text-muted)"
                font-size="11"
                font-weight="600"
                letter-spacing="0.04em"
              >
                {h.title}
              </text>
            ))}

            <g>
              {layout.edges.map((e, i) => {
                const a = layout.pos.get(e.source)!;
                const b = layout.pos.get(e.target)!;
                const x1 = a.x + a.w;
                const y1 = a.y + a.h / 2;
                const x2 = b.x;
                const y2 = b.y + b.h / 2;
                const dx = Math.max(38, (x2 - x1) * 0.45);
                const keep = lineage
                  ? lineage.has(e.source) && lineage.has(e.target)
                  : !hasQuery ||
                    matchesSearch(allNodesById.get(e.source), search) ||
                    matchesSearch(allNodesById.get(e.target), search);
                const isActiveEdge = Boolean(lineage && keep);
                const baseWidth = e.kind === "aligns_to_ro" || e.kind === "addresses_gap" ? 1.8 : 1.2;

                return (
                  <path
                    key={`${e.source}-${e.target}-${i}`}
                    d={`M ${x1} ${y1} C ${x1 + dx} ${y1}, ${x2 - dx} ${y2}, ${x2} ${y2}`}
                    class={`edge-path${keep ? "" : " dimmed"}`}
                    stroke={isActiveEdge ? "var(--c-edge-hi)" : "var(--c-edge)"}
                    stroke-width={isActiveEdge ? 2.1 : baseWidth}
                    opacity={isActiveEdge ? 0.95 : 0.75}
                  />
                );
              })}
            </g>

            <g>
              {Array.from(layout.pos.entries()).map(([id, box]) => {
                const item = box.item;
                const accentColor =
                  item.kind === "paper"
                    ? item.tier === "core"
                      ? NODE_COLOR.paperCore
                      : NODE_COLOR.paperTier2
                    : NODE_COLOR[item.kind] || NODE_COLOR.theme;
                const rawText =
                  item.kind === "paper"
                    ? `${item.citekey} (${item.year ?? "?"})`
                    : item.short_label || item.label;
                const maxChars = Math.floor((box.w - 20) / 6.3);
                const display =
                  rawText.length > maxChars ? rawText.slice(0, maxChars - 1) + "…" : rawText;
                const sub = item.kind === "paper" ? item.title : item.label;
                const keep =
                  (!lineage || lineage.has(id)) && (!hasQuery || matchesSearch(item, search));
                const cls = [
                  "node-group",
                  !keep ? "dimmed" : "",
                  keep && (hasSel || hasQuery) ? "highlighted" : "",
                  hasSel && id === selectedId ? "is-selected" : "",
                ]
                  .filter(Boolean)
                  .join(" ");

                return (
                  <g
                    key={id}
                    class={cls}
                    onClick={(ev) => {
                      ev.stopPropagation();
                      onSelectNode(id);
                    }}
                    onMouseMove={(ev) => onShowTip(ev, rawText, [sub])}
                    onMouseLeave={onHideTip}
                  >
                    <rect
                      class="node-card"
                      x={box.x}
                      y={box.y}
                      width={box.w}
                      height={box.h}
                      rx="6"
                      fill="var(--bg)"
                      stroke="var(--border-strong)"
                      stroke-width="1.2"
                    />
                    <rect
                      x={box.x + 1}
                      y={box.y + 4}
                      width="4"
                      height={box.h - 8}
                      rx="2"
                      fill={accentColor}
                    />
                    <text
                      x={box.x + 12}
                      y={box.y + 18}
                      fill="var(--text)"
                      font-size="11.2"
                      font-weight={item.kind === "paper" ? "500" : "600"}
                    >
                      {display}
                    </text>
                  </g>
                );
              })}
            </g>
          </g>
        </svg>
      </div>
    </section>
  );
}
