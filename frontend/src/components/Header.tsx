import type { DiagnosticsSummary, TabId } from "../types";
import {
  AlignmentIcon,
  BrandIcon,
  DashboardIcon,
  NetworkIcon,
  PanelRightIcon,
  SearchIcon,
} from "./Icons";

interface HeaderProps {
  title: string;
  generatedAt: string;
  summary: DiagnosticsSummary;
  activeTab: TabId;
  onTabChange: (tab: TabId) => void;
  search: string;
  onSearchChange: (value: string) => void;
  inspectorOpen: boolean;
  onToggleInspector: () => void;
}

export function Header({
  title,
  generatedAt,
  summary: s,
  activeTab,
  onTabChange,
  search,
  onSearchChange,
  inspectorOpen,
  onToggleInspector,
}: HeaderProps) {
  return (
    <header>
      <div class="brand">
        <span class="brand-badge">
          <BrandIcon />
          REFGRAPH
        </span>
        <div class="brand-text">
          <h1>{title}</h1>
          <small>
            {s.total_papers} papers ({s.core_papers} core, {s.tier2_papers} tier-2) · {s.gaps} gaps · {s.ros} ROs · generated {generatedAt}
          </small>
        </div>
      </div>

      <nav class="tabs" role="tablist" aria-label="Workspace views">
        <button
          class={`tab-btn${activeTab === "alignment" ? " active" : ""}`}
          role="tab"
          aria-selected={activeTab === "alignment"}
          onClick={() => onTabChange("alignment")}
        >
          <AlignmentIcon />
          Alignment Graph
        </button>
        <button
          class={`tab-btn${activeTab === "network" ? " active" : ""}`}
          role="tab"
          aria-selected={activeTab === "network"}
          onClick={() => onTabChange("network")}
        >
          <NetworkIcon />
          Paper Network
        </button>
        <button
          class={`tab-btn${activeTab === "dashboard" ? " active" : ""}`}
          role="tab"
          aria-selected={activeTab === "dashboard"}
          onClick={() => onTabChange("dashboard")}
        >
          <DashboardIcon />
          Coverage &amp; Diagnostics
        </button>
      </nav>

      <div class="header-actions">
        <div class="search-wrap">
          <span class="search-icon" aria-hidden="true">
            <SearchIcon />
          </span>
          <input
            class="search-input"
            type="search"
            value={search}
            placeholder="Search citekey, title, theme, gap..."
            aria-label="Search nodes"
            onInput={(e) => onSearchChange((e.currentTarget as HTMLInputElement).value.trim())}
          />
        </div>
        <button
          class={`btn${inspectorOpen ? " active-toggle" : ""}`}
          title="Toggle Inspector Panel"
          aria-label="Toggle Inspector Panel"
          aria-pressed={inspectorOpen}
          onClick={onToggleInspector}
        >
          <PanelRightIcon />
          Inspector
        </button>
      </div>
    </header>
  );
}
