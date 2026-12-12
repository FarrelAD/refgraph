import type { GraphDocument } from "./types";

export function loadGraphData(): GraphDocument {
  const el = document.getElementById("refgraph-data");
  if (!el || !el.textContent) {
    throw new Error("Missing #refgraph-data JSON payload.");
  }
  return JSON.parse(el.textContent) as GraphDocument;
}
