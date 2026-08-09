"""Rich-based terminal rendering for CsvSummary."""

from __future__ import annotations

from rich.console import Console
from rich.table import Table
from .analyzer import CsvSummary


def render_summary(console: Console, summary: CsvSummary) -> None:
    if not summary.header:
        console.print(f"[bold red]Empty file:[/bold red] {summary.path}")
        return

    col_count = len(summary.header)
    console.print(
        f"[bold]{summary.path}[/bold]  "
        f"[dim]{summary.row_count:,} rows x {col_count} cols[/dim]"
    )
    console.print()

    if summary.head_rows or summary.tail_rows:
        _render_preview(console, summary)


def _render_preview(console: Console, summary: CsvSummary) -> None:
    header = summary.header
    head_rows = summary.head_rows
    tail_rows = summary.tail_rows
    has_gap = summary.row_count > len(head_rows) + len(tail_rows)

    table = Table(title="Preview", show_lines=False, header_style="bold")
    for name in header:
        table.add_column(name, overflow="fold")

    for row in head_rows:
        table.add_row(*row)
    if has_gap:
        table.add_row(*(["⋮"] * len(header)), style="dim")
    for row in tail_rows:
        table.add_row(*row)

    console.print(table)
    console.print()
