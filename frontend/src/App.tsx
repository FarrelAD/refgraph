import { useCallback, useMemo, useState } from "preact/hooks";
import { AlignmentGraph } from "./components/AlignmentGraph";
import { Dashboard } from "./components/Dashboard";
import { Header } from "./components/Header";
import { Inspector } from "./components/Inspector";
import { PaperNetwork } from "./components/PaperNetwork";
import { Tooltip } from "./components/Tooltip";
import type {
  AlignMidMode,
  AlignTierFilter,
  GraphDocument,
  GraphNode,
  MatrixKind,
  MatrixSort,
  NetColorMode,
  TabId,
  TooltipState,
} from "./types";

const HIDDEN_TIP: TooltipState = { visible: false, x: 0, y: 0, title: "", lines: [] };

export function App({ doc }: { doc: GraphDocument }) {
  const papersById = useMemo(() => new Map(doc.papers.map((p) => [p.id, p])), [doc.papers]);
  const conceptsById = useMemo(() => new Map(doc.concepts.map((c) => [c.id, c])), [doc.concepts]);
  const allNodesById = useMemo(
    () => new Map<string, GraphNode>([...papersById, ...conceptsById]),
    [papersById, conceptsById]
  );

  const [activeTab, setActiveTab] = useState<TabId>("alignment");
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [inspectorOpen, setInspectorOpen] = useState(true);
  const [search, setSearch] = useState("");
  const [midMode, setMidMode] = useState<AlignMidMode>("challenge");
  const [tierFilter, setTierFilter] = useState<AlignTierFilter>("all");
  const [netMinShared, setNetMinShared] = useState(3);
  const [netColorMode, setNetColorMode] = useState<NetColorMode>("tier");
  const [matrixKind, setMatrixKind] = useState<MatrixKind>("gaps");
  const [matrixSort, setMatrixSort] = useState<MatrixSort>("year");
  const [tip, setTip] = useState<TooltipState>(HIDDEN_TIP);

  const selectNode = useCallback((id: string) => {
    setSelectedId(id);
    setInspectorOpen(true);
  }, []);

  const showTip = useCallback((e: MouseEvent, title: string, lines: string[]) => {
    setTip({
      visible: true,
      x: Math.min(e.clientX + 14, window.innerWidth - 340),
      y: Math.min(e.clientY + 14, window.innerHeight - 130),
      title,
      lines,
    });
  }, []);

  const hideTip = useCallback(() => setTip(HIDDEN_TIP), []);

  const selectedNode = selectedId ? allNodesById.get(selectedId) ?? null : null;

  return (
    <div class="app">
      <Header
        title={doc.title}
        generatedAt={doc.generated_at}
        summary={doc.diagnostics.summary}
        activeTab={activeTab}
        onTabChange={setActiveTab}
        search={search}
        onSearchChange={setSearch}
        inspectorOpen={inspectorOpen}
        onToggleInspector={() => setInspectorOpen((v) => !v)}
      />

      <div class="workspace">
        <div class="main-pane">
          <AlignmentGraph
            active={activeTab === "alignment"}
            doc={doc}
            papersById={papersById}
            allNodesById={allNodesById}
            midMode={midMode}
            onMidModeChange={setMidMode}
            tierFilter={tierFilter}
            onTierFilterChange={setTierFilter}
            selectedId={selectedId}
            onSelectNode={selectNode}
            onClearSelection={() => setSelectedId(null)}
            search={search}
            onShowTip={showTip}
            onHideTip={hideTip}
          />

          <PaperNetwork
            active={activeTab === "network"}
            doc={doc}
            papersById={papersById}
            minShared={netMinShared}
            onMinSharedChange={setNetMinShared}
            colorMode={netColorMode}
            onColorModeChange={setNetColorMode}
            selectedId={selectedId}
            onSelectNode={selectNode}
            search={search}
            onShowTip={showTip}
            onHideTip={hideTip}
          />

          <Dashboard
            active={activeTab === "dashboard"}
            doc={doc}
            allNodesById={allNodesById}
            matrixKind={matrixKind}
            onMatrixKindChange={setMatrixKind}
            matrixSort={matrixSort}
            onMatrixSortChange={setMatrixSort}
            search={search}
            onSelectNode={selectNode}
          />
        </div>

        <Inspector
          open={inspectorOpen}
          onClose={() => setInspectorOpen(false)}
          selectedNode={selectedNode}
          doc={doc}
          allNodesById={allNodesById}
          conceptsById={conceptsById}
          onSelectNode={selectNode}
        />
      </div>

      <Tooltip tip={tip} />
    </div>
  );
}
