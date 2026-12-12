import { useCallback, useEffect, useRef, useState } from "preact/hooks";

export interface PanZoomView {
  x: number;
  y: number;
  k: number;
}

export function usePanZoom(initial: PanZoomView = { x: 24, y: 20, k: 1 }) {
  const stageRef = useRef<HTMLDivElement>(null);
  const svgRef = useRef<SVGSVGElement>(null);
  const [view, setView] = useState<PanZoomView>(initial);
  const dragRef = useRef<{ active: boolean; sx: number; sy: number }>({
    active: false,
    sx: 0,
    sy: 0,
  });

  const viewRef = useRef<PanZoomView>(view);
  viewRef.current = view;

  useEffect(() => {
    const onMove = (e: MouseEvent) => {
      if (!dragRef.current.active) return;
      setView((prev) => ({
        ...prev,
        x: e.clientX - dragRef.current.sx,
        y: e.clientY - dragRef.current.sy,
      }));
    };
    const onUp = () => {
      dragRef.current.active = false;
    };
    window.addEventListener("mousemove", onMove);
    window.addEventListener("mouseup", onUp);
    return () => {
      window.removeEventListener("mousemove", onMove);
      window.removeEventListener("mouseup", onUp);
    };
  }, []);

  const onMouseDown = useCallback((e: MouseEvent) => {
    const target = e.target as Element | null;
    if (target?.closest(".node-group")) return;
    dragRef.current = {
      active: true,
      sx: e.clientX - viewRef.current.x,
      sy: e.clientY - viewRef.current.y,
    };
  }, []);

  const onWheel = useCallback((e: WheelEvent) => {
    e.preventDefault();
    const svg = svgRef.current;
    if (!svg) return;
    const rect = svg.getBoundingClientRect();
    const mx = e.clientX - rect.left;
    const my = e.clientY - rect.top;
    const factor = e.deltaY < 0 ? 1.1 : 0.9;

    setView((prev) => {
      const nk = Math.max(0.25, Math.min(2.8, prev.k * factor));
      return {
        x: mx - ((mx - prev.x) / prev.k) * nk,
        y: my - ((my - prev.y) / prev.k) * nk,
        k: nk,
      };
    });
  }, []);

  const fit = useCallback((fitW?: number, fitH?: number) => {
    const stage = stageRef.current;
    if (!stage) return;
    const rect = stage.getBoundingClientRect();
    if (fitW && fitH && rect.width > 0 && rect.height > 0) {
      const scale = Math.min(1, (rect.width - 40) / fitW, (rect.height - 40) / fitH);
      const k = Math.max(0.4, scale);
      setView({
        x: Math.max(20, (rect.width - fitW * k) / 2),
        y: 20,
        k,
      });
    } else {
      setView({ x: 24, y: 20, k: 1 });
    }
  }, []);

  return {
    stageRef,
    svgRef,
    transform: `translate(${view.x},${view.y}) scale(${view.k})`,
    onMouseDown,
    onWheel,
    fit,
  };
}
