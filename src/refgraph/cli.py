"""Typer CLI entry point for refgraph."""

from __future__ import annotations

import functools
import http.server
import socketserver
import webbrowser
from pathlib import Path

import typer
from rich.console import Console
from rich.table import Table

from refgraph import __version__
from refgraph.builder import build_graph
from refgraph.config import detect_workspace_layout, load_workspace_config
from refgraph.render import write_outputs

app = typer.Typer(
    name="refgraph",
    help=(
        "Interactive research reference synthesis, alignment (benang merah), "
        "and coverage visualizer."
    ),
    no_args_is_help=True,
)
console = Console()


def _version_callback(value: bool) -> None:
    if value:
        typer.echo(f"refgraph {__version__}")
        raise typer.Exit()


@app.callback()
def main(
    version: bool = typer.Option(
        False,
        "--version",
        "-V",
        callback=_version_callback,
        is_eager=True,
        help="Show refgraph version and exit.",
    ),
) -> None:
    """Interactive research reference synthesis and alignment visualizer."""


@app.command()
def init(
    root: Path | None = typer.Option(
        None, "--root", help="Workspace root directory (default: current directory)."
    ),
    force: bool = typer.Option(False, "--force", help="Overwrite an existing refgraph.toml."),
) -> None:
    """Detect workspace layout and generate refgraph.toml."""
    target_root = (root or Path.cwd()).resolve()
    config_path = target_root / "refgraph.toml"
    if config_path.exists() and not force:
        console.print(
            f"[yellow]{config_path}[/yellow] already exists. "
            "Pass [bold]--force[/bold] to overwrite."
        )
        raise typer.Exit(code=1)

    layout = detect_workspace_layout(target_root)
    lines = [
        "[project]",
        f'title = "{layout["title"]}"',
        'output_dir = ".refgraph"',
        "min_coverage_threshold = 3",
        "",
        "[sources]",
    ]
    if layout["has_refman"]:
        lines.append("# bibtex, lockfile, and notes_dir are auto-inherited from refman.toml")
    else:
        bibs = ", ".join(f'"{b}"' for b in layout["bibtex"])
        lines.append(f"bibtex = [{bibs}]")
        if layout["lockfile"]:
            lines.append(f'lockfile = "{layout["lockfile"]}"')
        if layout["notes_dir"]:
            lines.append(f'notes_dir = "{layout["notes_dir"]}"')
        else:
            lines.append('# notes_dir = "research/notes"')

    if layout["matrix"]:
        lines.append(f'matrix = "{layout["matrix"]}"')
    else:
        lines.append('# matrix = "research/02-literature-matrix.md"')

    if layout["alignment"]:
        lines.append(f'alignment = "{layout["alignment"]}"')
    else:
        lines.append('# alignment = "research/03-problem-alignment.md"')

    lines.extend(
        [
            "",
            "# Optional declarative entries (for workspaces without Markdown synthesis tables):",
            "# [[gaps]]",
            '# id = "GAP-1"',
            '# label = "Example Research Gap"',
            '# papers = ["citekey2026"]',
            "",
        ]
    )

    config_path.write_text("\n".join(lines), encoding="utf-8")
    console.print(f"[bold green]Created[/bold green] [cyan]{config_path}[/cyan]")


@app.command()
def build(
    root: Path | None = typer.Option(None, "--root", help="Workspace root directory."),
    out: Path | None = typer.Option(
        None,
        "--out",
        "-o",
        help="Output HTML file path (default: <output_dir>/index.html).",
    ),
    json_out: Path | None = typer.Option(
        None, "--json", help="Optional normalized JSON graph output path."
    ),
    config_file: Path | None = typer.Option(None, "--config", "-c", help="Path to refgraph.toml."),
    include_excluded: bool = typer.Option(
        False,
        "--include-excluded",
        help="Include non-verified/excluded lockfile entries.",
    ),
) -> None:
    """Parse workspace sources and build the interactive offline HTML visualization."""
    cfg = load_workspace_config(root=root, config_file=config_file)
    doc = build_graph(cfg, include_excluded=include_excluded)

    html_path = out if out is not None else (cfg.output_dir / "index.html")
    written_html, written_json = write_outputs(doc, html_path=html_path, json_path=json_out)

    s = doc.diagnostics.summary
    console.print(
        f"[bold green]Built refgraph v{__version__}[/bold green] -> [cyan]{written_html}[/cyan]"
    )
    if written_json is not None:
        console.print(f"[dim]JSON graph exported -> {written_json}[/dim]")
    console.print(
        f"Papers: [bold]{s['total_papers']}[/bold] "
        f"({s['core_papers']} core, {s['tier2_papers']} tier-2) | "
        f"Gaps: [bold]{s['gaps']}[/bold] | Challenges: [bold]{s['challenges']}[/bold] | "
        f"Themes: [bold]{s['themes']}[/bold] | RQs: [bold]{s['rqs']}[/bold] | "
        f"ROs: [bold]{s['ros']}[/bold]"
    )
    if doc.diagnostics.orphan_papers:
        console.print(
            f"[yellow]Orphan papers ({len(doc.diagnostics.orphan_papers)}):[/yellow] "
            f"{', '.join(doc.diagnostics.orphan_papers)}"
        )
    if doc.diagnostics.unresolved_citekeys:
        console.print(
            f"[red]Unresolved citekeys ({len(doc.diagnostics.unresolved_citekeys)})[/red] "
            "— run `refgraph check` for details."
        )


@app.command()
def serve(
    root: Path | None = typer.Option(None, "--root", help="Workspace root directory."),
    port: int = typer.Option(8765, "--port", "-p", help="Local port to serve the interactive UI."),
    no_open: bool = typer.Option(False, "--no-open", help="Do not open the browser automatically."),
    config_file: Path | None = typer.Option(None, "--config", "-c", help="Path to refgraph.toml."),
    include_excluded: bool = typer.Option(
        False,
        "--include-excluded",
        help="Include non-verified/excluded lockfile entries.",
    ),
) -> None:
    """Build and serve the interactive refgraph UI on localhost."""
    cfg = load_workspace_config(root=root, config_file=config_file)
    doc = build_graph(cfg, include_excluded=include_excluded)
    html_path = cfg.output_dir / "index.html"
    write_outputs(doc, html_path=html_path, json_path=cfg.output_dir / "graph.json")

    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(cfg.output_dir))
    url = f"http://127.0.0.1:{port}/index.html"
    console.print(
        f"[bold green]Serving refgraph[/bold green] at [link={url}]{url}[/link] (Ctrl+C to stop)"
    )

    with socketserver.TCPServer(("127.0.0.1", port), handler) as httpd:
        if not no_open:
            webbrowser.open(url)
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            console.print("\n[dim]Server stopped.[/dim]")


@app.command()
def check(
    root: Path | None = typer.Option(None, "--root", help="Workspace root directory."),
    min_coverage: int | None = typer.Option(
        None, "--min-coverage", help="Override minimum papers per Gap/RO threshold."
    ),
    strict: bool = typer.Option(
        False,
        "--strict",
        help="Exit with code 1 if orphans or unresolved citekeys are found.",
    ),
    config_file: Path | None = typer.Option(None, "--config", "-c", help="Path to refgraph.toml."),
    include_excluded: bool = typer.Option(
        False,
        "--include-excluded",
        help="Include non-verified/excluded lockfile entries.",
    ),
) -> None:
    """Inspect reference alignment coverage, orphans, and unresolved citekeys."""
    cfg = load_workspace_config(root=root, config_file=config_file)
    if min_coverage is not None and min_coverage >= 1:
        cfg = type(cfg)(**{**cfg.__dict__, "min_coverage_threshold": min_coverage})

    doc = build_graph(cfg, include_excluded=include_excluded)
    d = doc.diagnostics
    s = d.summary

    summary_table = Table(title=f"refgraph Check — {doc.title}")
    summary_table.add_column("Metric", style="cyan")
    summary_table.add_column("Count", justify="right", style="bold")
    summary_table.add_row(
        "Verified Papers (Core / Tier-2)",
        f"{s['total_papers']} ({s['core_papers']} / {s['tier2_papers']})",
    )
    summary_table.add_row("Aligned Papers (Linked to Gap or RO)", str(s["linked_papers"]))
    summary_table.add_row("Orphan Papers (0 Gap & 0 RO links)", str(s["orphan_papers"]))
    summary_table.add_row("Missing Reading Notes", str(len(d.papers_without_notes)))
    summary_table.add_row(
        "Research Gaps / Challenges / Themes",
        f"{s['gaps']} / {s['challenges']} / {s['themes']}",
    )
    summary_table.add_row("RQs / ROs", f"{s['rqs']} / {s['ros']}")
    summary_table.add_row("Unresolved Citekeys", str(len(d.unresolved_citekeys)))
    console.print(summary_table)

    cov_table = Table(title=f"Gap & Objective Coverage (threshold >= {d.min_coverage_threshold})")
    cov_table.add_column("ID", style="bold")
    cov_table.add_column("Type")
    cov_table.add_column("Papers", justify="right")
    cov_table.add_column("Status")

    for kind_key, kind_label in (("gaps", "Gap"), ("ros", "RO")):
        mat = doc.matrices.get(kind_key, {})
        cols = mat.get("columns", [])
        rows = mat.get("rows", [])
        for ci, col in enumerate(cols):
            count = sum(1 for r in rows if r["values"][ci] > 0)
            status = (
                "[green]OK[/green]"
                if count >= d.min_coverage_threshold
                else "[yellow]THIN[/yellow]"
            )
            cov_table.add_row(col["id"], kind_label, str(count), status)
    console.print(cov_table)

    if d.orphan_papers:
        console.print(f"[yellow]Orphan papers:[/yellow] {', '.join(d.orphan_papers)}")
    if d.papers_without_notes:
        console.print(f"[yellow]Missing notes:[/yellow] {', '.join(d.papers_without_notes)}")
    if d.unresolved_citekeys:
        unres_table = Table(title="Unresolved Citekeys")
        unres_table.add_column("Citekey", style="red")
        unres_table.add_column("Source")
        unres_table.add_column("Target")
        for item in d.unresolved_citekeys:
            unres_table.add_row(item["citekey"], item["referenced_in"], item["target"])
        console.print(unres_table)

    if strict and (d.orphan_papers or d.unresolved_citekeys):
        raise typer.Exit(code=1)


if __name__ == "__main__":
    app()
