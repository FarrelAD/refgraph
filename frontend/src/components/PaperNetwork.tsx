import { useMemo, useState } from "preact/hooks";
import { usePanZoom } from "../hooks/usePanZoom";
import type { GraphDocument, NetColorMode, PaperNode } from "../types";
import { NODE_COLOR, exportSvg, matchesSearch, yearColor } from "../utils";
import { DownloadIcon, RelayoutIcon } from "./Icons";

interface PaperNetworkProps {
  active: boolean;
  doc: GraphDocument;
  papersById: Map<string, PaperNode>;
  minShared: number;
  onMinSharedChange: (val: number) => void;
  colorMode: NetColorMode;
  onColorModeChange: (mode: NetColorMode) => void;
  selectedId: string | null;
  onSelectNode: (id: string) => void;
  search: string;
  onShowTip: (e: MouseEvent, title: string, lines: string[]) => void;
  onHideTip: () => void;
}

interface SimNode {
  id: string;
  paper: PaperNode;
  x: number;
  y: number;
  radius: number;
}

export function PaperNetwork({
  active,
  doc,
  papersById,
  minShared,
  onMinSharedChange,
  colorMode,
  onColorModeChange,
  selectedId,
  onSelectNode,
  search,
  onShowTip,
  onHideTip,
}: PaperNetworkProps) {
  const [layoutSeed, setLayoutSeed] = useState(0);
  const { stageRef, svgRef, transform, onMouseDown, onWheel, fit } = usePanZoom({
    x: 24,
    y: 20,
    k: 1,
  });

  const sim = useMemo(() => {
    const W = 960;
    const H = 620;
    const links = doc.paper_similarity.filter((e) => e.shared_count >= minShared);

    const degree = new Map(doc.papers.map((p) => [p.id, 0]));
    for (const e of links) {
      degree.set(e.source, (degree.get(e.source) || 0) + 1);
      degree.set(e.target, (degree.get(e.target) || 0) + 1);
    }

    const nodes = doc.papers.map((p, i) => {
      const angle = (2 * Math.PI * i) / Math.max(1, doc.papers.length);
      const r = Math.min(W, H) * 0.34;
      return {
        id: p.id,
        paper: p,
        x: W / 2 + r * Math.cos(angle),
        y: H / 2 + r * Math.sin(angle),
        vx: 0,
        vy: 0,
        radius: 10 + Math.min(12, (degree.get(p.id) || 0) * 1.1),
      };
    });
    const nodeById = new Map(nodes.map((n) => [n.id, n]));

    for (let iter = 0; iter < 180; iter++) {
      for (let i = 0; i < nodes.length; i++) {
        for (let j = i + 1; j < nodes.length; j++) {
          const a = nodes[i];
          const b = nodes[j];
          const dx = b.x - a.x;
          const dy = b.y - a.y;
          const dist2 = dx * dx + dy * dy + 0.1;
          const dist = Math.sqrt(dist2);
          const rep = 4200 / dist2;
          const fx = (dx / dist) * rep;
          const fy = (dy / dist) * rep;
          a.vx -= fx;
          a.vy -= fy;
          b.vx += fx;
          b.vy += fy;
        }
      }
      for (const e of links) {
        const a = nodeById.get(e.source);
        const b = nodeById.get(e.target);
        if (!a || !b) continue;
        const dx = b.x - a.x;
        const dy = b.y - a.y;
        const dist = Math.sqrt(dx * dx + dy * dy) || 1;
        const targetDist = Math.max(85, 190 - e.shared_count * 14);
        const f = (dist - targetDist) * 0.015;
        const fx = (dx / dist) * f;
        const fy = (dy / dist) * f;
        a.vx += fx;
        a.vy += fy;
        b.vx -= fx;
        b.vy -= fy;
      }
      for (const n of nodes) {
        n.vx += (W / 2 - n.x) * 0.004;
        n.vy += (H / 2 - n.y) * 0.004;
        n.vx *= 0.84;
        n.vy *= 0.84;
        n.x += n.vx;
        n.y += n.vy;
      }
    }

    const simNodes: SimNode[] = nodes.map((n) => ({
      id: n.id,
      paper: n.paper,
      x: n.x,
      y: n.y,
      radius: n.radius,
    }));
    return { nodes: simNodes, nodeById: new Map(simNodes.map((n) => [n.id, n])), links };
  }, [doc, minShared, layoutSeed]);

  const sel = selectedId && papersById.has(selectedId) ? selectedId : null;
  const neighbors = useMemo(() => {
    const s = new Set<string>();
    if (!sel) return s;
    s.add(sel);
    for (const e of sim.links) {
      if (e.source === sel) s.add(e.target);
      if (e.target === sel) s.add(e.source);
    }
    return s;
  }, [sel, sim.links]);

  const hasQuery = Boolean(search);

  return (
    <section class={`view-panel${active ? " active" : ""}`}>
      <div class="toolbar">
        <div class="toolbar-group">
          <label for="net-min-shared">Min Shared Links</label>
          <input
            id="net-min-shared"
            class="slider"
            type="range"
            min={1}
            max={8}
            value={minShared}
            onInput={(e) => onMinSharedChange(parseInt((e.currentTarget as HTMLInputElement).value, 10))}
          />
          <span class="range-val">{minShared}</span>
        </div>
        <div class="toolbar-group">
          <label for="net-color-mode">Color by</label>
          <select
            id="net-color-mode"
            class="control"
            value={colorMode}
            onChange={(e) =>
              onColorModeChange((e.currentTarget as HTMLSelectElement).value as NetColorMode)
            }
          >
            <option value="tier">Tier (Core vs Tier-2)</option>
            <option value="year">Publication Year</option>
          </select>
        </div>
        <span class="toolbar-sep" aria-hidden="true" />
        <div class="toolbar-group">
          <button
            class="btn sm"
            onClick={() => {
              setLayoutSeed((s) => s + 1);
              fit();
            }}
          >
            <RelayoutIcon />
            Re-run Layout
          </button>
          <button class="btn sm" onClick={() => exportSvg(svgRef.current, "refgraph-paper-network.svg")}>
            <DownloadIcon />
            Export SVG
          </button>
        </div>
        <span class="net-stats">
          {doc.papers.length} papers · {sim.links.length} links (≥ {minShared} shared themes/challenges/gaps)
        </span>
      </div>

      <div class="svg-stage" ref={stageRef} onMouseDown={onMouseDown} onWheel={onWheel}>
        <svg ref={svgRef} xmlns="http://www.w3.org/2000/svg">
          <g transform={transform}>
            <g>
              {sim.links.map((e) => {
                const a = sim.nodeById.get(e.source)!;
                const b = sim.nodeById.get(e.target)!;
                const keep = sel
                  ? e.source === sel || e.target === sel
                  : !hasQuery ||
                    matchesSearch(papersById.get(e.source), search) ||
                    matchesSearch(papersById.get(e.target), search);

                const tipLines = [
                  `Shared: ${e.shared_count} (Jaccard ${e.jaccard})`,
                  ...(e.shared_gaps.length ? [`Gaps: ${e.shared_gaps.join(", ")}`] : []),
                  ...(e.shared_challenges.length ? [`Challenges: ${e.shared_challenges.length}`] : []),
                  ...(e.shared_themes.length ? [`Themes: ${e.shared_themes.join(", ")}`] : []),
                ];

                return (
                  <line
                    key={`${e.source}-${e.target}`}
                    x1={a.x}
                    y1={a.y}
                    x2={b.x}
                    y2={b.y}
                    class={`edge-path${keep ? "" : " dimmed"}`}
                    stroke={sel && keep ? "var(--c-edge-hi)" : "var(--c-edge)"}
                    stroke-width={Math.min(4.2, 0.9 + e.shared_count * 0.45)}
                    opacity="0.8"
                    onMouseMove={(ev) => onShowTip(ev, `${e.source} ↔ ${e.target}`, tipLines)}
                    onMouseLeave={onHideTip}
                  />
                );
              })}
            </g>

            <g>
              {sim.nodes.map((n) => {
                const fill =
                  colorMode === "year"
                    ? yearColor(n.paper.year)
                    : n.paper.tier === "core"
                      ? NODE_COLOR.paperCore
                      : NODE_COLOR.paperTier2;
                const keep =
                  (!sel || neighbors.has(n.id)) && (!hasQuery || matchesSearch(n.paper, search));
                const cls = [
                  "node-group",
                  !keep ? "dimmed" : "",
                  sel && n.id === sel ? "is-selected" : "",
                ]
                  .filter(Boolean)
                  .join(" ");

                return (
                  <g
                    key={n.id}
                    class={cls}
                    onClick={(ev) => {
                      ev.stopPropagation();
                      onSelectNode(n.id);
                    }}
                    onMouseMove={(ev) =>
                      onShowTip(ev, `${n.paper.citekey} (${n.paper.year ?? "?"})`, [n.paper.title])
                    }
                    onMouseLeave={onHideTip}
                  >
                    <circle
                      class="net-circle"
                      cx={n.x}
                      cy={n.y}
                      r={n.radius}
                      fill={fill}
                      stroke="var(--bg)"
                      stroke-width="2.5"
                    />
                    <text
                      class="net-label"
                      x={n.x}
                      y={n.y + n.radius + 14}
                      text-anchor="middle"
                      fill="var(--text)"
                      font-size="11"
                      font-weight="500"
                    >
                      {n.paper.citekey}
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
