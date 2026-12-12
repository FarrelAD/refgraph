export type TabId = "alignment" | "network" | "dashboard";
export type AlignMidMode = "challenge" | "theme" | "none";
export type AlignTierFilter = "all" | "core" | "tier2";
export type NetColorMode = "tier" | "year";
export type MatrixKind = "gaps" | "challenges" | "ros" | "themes";
export type MatrixSort = "year" | "count" | "alpha";

export interface PaperNode {
  id: string;
  citekey: string;
  title: string;
  authors: string;
  year: number | null;
  venue: string;
  doi: string;
  url: string;
  scope: string;
  tier: string;
  paper_type: string;
  context: string;
  themes: string[];
  claims: string[];
  gap_trigger: string;
  has_note: boolean;
  note_path: string | null;
  kind: "paper";
}

export interface ConceptNode {
  id: string;
  kind: "theme" | "challenge" | "gap" | "macro_gap" | "rq" | "ro";
  label: string;
  short_label: string;
  description: string;
  meta: Record<string, string | undefined>;
}

export type GraphNode = PaperNode | ConceptNode;

export interface GraphEdge {
  source: string;
  target: string;
  kind: string;
  weight: number;
  label: string;
}

export interface PaperSimilarityEdge {
  source: string;
  target: string;
  shared_count: number;
  jaccard: number;
  shared_themes: string[];
  shared_challenges: string[];
  shared_gaps: string[];
}

export interface MatrixColumn {
  id: string;
  label: string;
  full_label: string;
}

export interface MatrixRow {
  id: string;
  label: string;
  year: number | null;
  values: number[];
}

export interface MatrixData {
  columns: MatrixColumn[];
  rows: MatrixRow[];
}

export interface ThinItem {
  id: string;
  paper_count: number;
}

export interface UnresolvedCitekey {
  citekey: string;
  referenced_in: string;
  target: string;
}

export interface DiagnosticsSummary {
  total_papers: number;
  core_papers: number;
  tier2_papers: number;
  linked_papers: number;
  orphan_papers: number;
  gaps: number;
  challenges: number;
  themes: number;
  rqs: number;
  ros: number;
  edges: number;
}

export interface Diagnostics {
  orphan_papers: string[];
  papers_without_notes: string[];
  thin_gaps: ThinItem[];
  thin_objectives: ThinItem[];
  unresolved_citekeys: UnresolvedCitekey[];
  min_coverage_threshold: number;
  summary: DiagnosticsSummary;
}

export interface GraphDocument {
  schema_version: number;
  generated_at: string;
  title: string;
  papers: PaperNode[];
  concepts: ConceptNode[];
  edges: GraphEdge[];
  paper_similarity: PaperSimilarityEdge[];
  matrices: Record<string, MatrixData | undefined>;
  diagnostics: Diagnostics;
}

export interface TooltipState {
  visible: boolean;
  x: number;
  y: number;
  title: string;
  lines: string[];
}
