import type { ConceptNode, GraphDocument, GraphNode, PaperNode } from "../types";
import { CloseIcon, PointerIcon } from "./Icons";

interface InspectorProps {
  open: boolean;
  onClose: () => void;
  selectedNode: GraphNode | null;
  doc: GraphDocument;
  allNodesById: Map<string, GraphNode>;
  conceptsById: Map<string, ConceptNode>;
  onSelectNode: (id: string) => void;
}

export function Inspector({
  open,
  onClose,
  selectedNode,
  doc,
  allNodesById,
  conceptsById,
  onSelectNode,
}: InspectorProps) {
  const isEmpty = !selectedNode;
  const heading = !selectedNode
    ? "Inspector"
    : selectedNode.kind === "paper"
      ? selectedNode.citekey
      : selectedNode.short_label || selectedNode.id;

  return (
    <aside class={`inspector${open ? "" : " collapsed"}`} aria-label="Node Inspector">
      <div class={`inspector-head${isEmpty ? " is-empty" : ""}`}>
        <strong>{heading}</strong>
        <button
          class="btn ghost icon"
          title="Close Inspector"
          aria-label="Close Inspector"
          onClick={onClose}
        >
          <CloseIcon size={14} />
        </button>
      </div>
      <div class="inspector-body">
        {!selectedNode ? (
          <div class="inspector-empty">
            <div class="inspector-empty-icon" aria-hidden="true">
              <PointerIcon />
            </div>
            <div>
              Click any paper, challenge, theme, gap, RQ, or RO node to inspect its details and
              trace its alignment lineage.
            </div>
          </div>
        ) : selectedNode.kind === "paper" ? (
          <PaperInspector
            node={selectedNode}
            doc={doc}
            conceptsById={conceptsById}
            onSelectNode={onSelectNode}
          />
        ) : (
          <ConceptInspector
            node={selectedNode}
            doc={doc}
            allNodesById={allNodesById}
            onSelectNode={onSelectNode}
          />
        )}
      </div>
    </aside>
  );
}

function PaperInspector({
  node,
  doc,
  conceptsById,
  onSelectNode,
}: {
  node: PaperNode;
  doc: GraphDocument;
  conceptsById: Map<string, ConceptNode>;
  onSelectNode: (id: string) => void;
}) {
  const linkedConcepts = doc.edges
    .filter((e) => e.source === node.id)
    .map((e) => conceptsById.get(e.target))
    .filter((c): c is ConceptNode => Boolean(c));

  const gaps = linkedConcepts.filter((c) => c.kind === "gap" || c.kind === "macro_gap");
  const challenges = linkedConcepts.filter((c) => c.kind === "challenge");
  const directRos = linkedConcepts.filter((c) => c.kind === "ro");
  const tierClass = node.tier === "core" ? "badge-paper" : "badge-tier2";

  return (
    <>
      <div>
        <span class={`pill ${tierClass}`}>{node.tier.toUpperCase()}</span>
        {node.year && <span class="pill">{node.year}</span>}
        {node.paper_type && <span class="pill">{node.paper_type}</span>}
      </div>
      <h3 class="insp-title">{node.title}</h3>
      {node.authors && (
        <div style={{ color: "var(--text-muted)", fontSize: "12px", marginBottom: "4px" }}>
          {node.authors}
        </div>
      )}
      {node.venue && (
        <div style={{ color: "var(--text-muted)", fontSize: "11.5px", marginBottom: "8px" }}>
          <em>{node.venue}</em>
        </div>
      )}
      {node.url && (
        <div style={{ marginBottom: "8px" }}>
          <a class="insp-link" href={node.url} target="_blank" rel="noopener">
            {node.doi || node.url} <span aria-hidden="true">↗</span>
          </a>
        </div>
      )}
      {node.context && (
        <>
          <div class="sec-title">Context</div>
          <div>{node.context}</div>
        </>
      )}

      <div class="sec-title">Linked Gaps ({gaps.length})</div>
      <div>
        {gaps.length ? (
          gaps.map((g) => (
            <span
              key={g.id}
              class="pill badge-gap clickable"
              onClick={() => onSelectNode(g.id)}
            >
              {g.short_label || g.id}
            </span>
          ))
        ) : (
          <span style={{ color: "var(--text-muted)" }}>None</span>
        )}
      </div>

      <div class="sec-title">Linked Challenges ({challenges.length})</div>
      <div>
        {challenges.length ? (
          challenges.map((c) => (
            <span
              key={c.id}
              class="pill badge-challenge clickable"
              onClick={() => onSelectNode(c.id)}
            >
              {c.short_label}
            </span>
          ))
        ) : (
          <span style={{ color: "var(--text-muted)" }}>None</span>
        )}
      </div>

      {directRos.length > 0 && (
        <>
          <div class="sec-title">Direct Method/Metric Links to RO</div>
          <div>
            {directRos.map((r) => (
              <span
                key={r.id}
                class="pill badge-ro clickable"
                onClick={() => onSelectNode(r.id)}
              >
                {r.short_label}
              </span>
            ))}
          </div>
        </>
      )}

      <div class="sec-title">Themes ({node.themes.length})</div>
      <div>
        {node.themes.length ? (
          node.themes.map((t) => (
            <span key={t} class="pill">
              {t}
            </span>
          ))
        ) : (
          <span style={{ color: "var(--text-muted)" }}>None</span>
        )}
      </div>

      {node.claims.length > 0 && (
        <>
          <div class="sec-title">Verified Claims ({node.claims.length})</div>
          <ul class="claim-list">
            {node.claims.map((c, idx) => (
              <li key={idx}>{c}</li>
            ))}
          </ul>
        </>
      )}

      {node.gap_trigger && (
        <>
          <div class="sec-title">Critical Reflection / Gap Trigger</div>
          <div class="quote-box">{node.gap_trigger}</div>
        </>
      )}

      {node.note_path && (
        <>
          <div class="sec-title">Note File</div>
          <code class="inline-path">{node.note_path}</code>
        </>
      )}
    </>
  );
}

function ConceptInspector({
  node,
  doc,
  allNodesById,
  onSelectNode,
}: {
  node: ConceptNode;
  doc: GraphDocument;
  allNodesById: Map<string, GraphNode>;
  onSelectNode: (id: string) => void;
}) {
  const incoming = doc.edges
    .filter((e) => e.target === node.id)
    .map((e) => allNodesById.get(e.source))
    .filter((n): n is GraphNode => Boolean(n));
  const outgoing = doc.edges
    .filter((e) => e.source === node.id)
    .map((e) => allNodesById.get(e.target))
    .filter((n): n is GraphNode => Boolean(n));
  const supportingPapers = incoming.filter((n): n is PaperNode => n.kind === "paper");

  return (
    <>
      <div>
        <span class={`pill badge-${node.kind}`}>{node.kind.replace("_", " ").toUpperCase()}</span>
        <span class="pill mono">{node.id}</span>
      </div>
      <h3 class="insp-title">{node.label}</h3>
      {node.description && <p style={{ margin: "0 0 10px" }}>{node.description}</p>}
      {node.meta?.method && (
        <>
          <div class="sec-title">Method / Artifact</div>
          <div>{node.meta.method}</div>
        </>
      )}
      {node.meta?.metrics && (
        <>
          <div class="sec-title">Metrics &amp; Target</div>
          <div>{node.meta.metrics}</div>
        </>
      )}

      <div class="sec-title">Supporting Papers ({supportingPapers.length})</div>
      <div>
        {supportingPapers.length ? (
          supportingPapers.map((p) => (
            <span
              key={p.id}
              class="pill mono clickable"
              onClick={() => onSelectNode(p.id)}
            >
              {p.citekey} ({p.year ?? "?"})
            </span>
          ))
        ) : (
          <span style={{ color: "var(--text-muted)" }}>None directly linked</span>
        )}
      </div>

      {outgoing.length > 0 && (
        <>
          <div class="sec-title">Connects To ({outgoing.length})</div>
          <div>
            {outgoing.map((o) => (
              <span
                key={o.id}
                class={`pill badge-${o.kind} clickable`}
                onClick={() => onSelectNode(o.id)}
              >
                {o.kind === "paper" ? o.citekey : o.short_label || o.id}
              </span>
            ))}
          </div>
        </>
      )}
    </>
  );
}
