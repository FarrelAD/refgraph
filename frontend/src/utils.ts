import type { GraphEdge, GraphNode } from "./types";

export const NODE_COLOR: Record<string, string> = {
  paperCore: "var(--c-paper)",
  paperTier2: "var(--c-tier2)",
  challenge: "var(--c-challenge)",
  theme: "var(--c-theme)",
  gap: "var(--c-gap)",
  macro_gap: "var(--c-macro)",
  rq: "var(--c-rq)",
  ro: "var(--c-ro)",
};

const HEX_VARS: Array<[RegExp, string]> = [
  [/var\(--bg-canvas\)/g, "#f8fafc"],
  [/var\(--bg\)/g, "#ffffff"],
  [/var\(--border-strong\)/g, "#cbd5e1"],
  [/var\(--border\)/g, "#e2e8f0"],
  [/var\(--text-muted\)/g, "#64748b"],
  [/var\(--text\)/g, "#0f172a"],
  [/var\(--c-paper\)/g, "#2563eb"],
  [/var\(--c-tier2\)/g, "#0891b2"],
  [/var\(--c-challenge\)/g, "#d97706"],
  [/var\(--c-theme\)/g, "#ca8a04"],
  [/var\(--c-gap\)/g, "#e11d48"],
  [/var\(--c-macro\)/g, "#be123c"],
  [/var\(--c-rq\)/g, "#7c3aed"],
  [/var\(--c-ro\)/g, "#059669"],
  [/var\(--c-edge-hi\)/g, "#2563eb"],
  [/var\(--c-edge\)/g, "#cbd5e1"],
];

export function yearColor(year: number | null): string {
  if (!year) return "#64748b";
  if (year <= 2022) return "#4f46e5";
  if (year === 2023) return "#2563eb";
  if (year === 2024) return "#0891b2";
  if (year === 2025) return "#059669";
  return "#d97706";
}

export function getConnectedLineage(startId: string, edges: GraphEdge[]): Set<string> {
  const outAdj = new Map<string, string[]>();
  const inAdj = new Map<string, string[]>();
  for (const e of edges) {
    if (!outAdj.has(e.source)) outAdj.set(e.source, []);
    if (!inAdj.has(e.target)) inAdj.set(e.target, []);
    outAdj.get(e.source)!.push(e.target);
    inAdj.get(e.target)!.push(e.source);
  }
  const visited = new Set<string>([startId]);

  let q = [startId];
  while (q.length) {
    const cur = q.shift()!;
    for (const nxt of outAdj.get(cur) || []) {
      if (!visited.has(nxt)) {
        visited.add(nxt);
        q.push(nxt);
      }
    }
  }

  q = [startId];
  const backVisited = new Set<string>([startId]);
  while (q.length) {
    const cur = q.shift()!;
    for (const prev of inAdj.get(cur) || []) {
      if (!backVisited.has(prev)) {
        backVisited.add(prev);
        visited.add(prev);
        q.push(prev);
      }
    }
  }
  return visited;
}

export function matchesSearch(node: GraphNode | undefined, query: string): boolean {
  if (!query) return true;
  if (!node) return false;
  const q = query.toLowerCase();
  const hay =
    node.kind === "paper"
      ? `${node.citekey} ${node.title} ${node.authors} ${node.year ?? ""} ${node.themes.join(" ")} ${node.paper_type}`.toLowerCase()
      : `${node.id} ${node.label} ${node.description}`.toLowerCase();
  return hay.includes(q);
}

export function exportSvg(svgEl: SVGSVGElement | null, filename: string): void {
  if (!svgEl) return;
  const clone = svgEl.cloneNode(true) as SVGSVGElement;
  clone.setAttribute("xmlns", "http://www.w3.org/2000/svg");
  clone.style.backgroundColor = "#f8fafc";
  clone.style.fontFamily =
    '"Inter", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif';

  let serialized = clone.outerHTML;
  for (const [pattern, hex] of HEX_VARS) {
    serialized = serialized.replace(pattern, hex);
  }

  const blob = new Blob([serialized], { type: "image/svg+xml;charset=utf-8" });
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = filename;
  a.click();
  URL.revokeObjectURL(a.href);
}
