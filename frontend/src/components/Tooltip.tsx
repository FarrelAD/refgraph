import type { TooltipState } from "../types";

export function Tooltip({ tip }: { tip: TooltipState }) {
  if (!tip.visible) return null;
  return (
    <div
      class="tooltip"
      role="tooltip"
      style={{ display: "block", left: `${tip.x}px`, top: `${tip.y}px` }}
    >
      <strong>{tip.title}</strong>
      {tip.lines.map((line, i) => (
        <span key={i} class="tip-sub">
          {line}
        </span>
      ))}
    </div>
  );
}
