"""csvglance command-line entrypoint."""

from __future__ import annotations

import sys

import click
from rich.console import Console

from .analyzer import analyze_csv
from .display import render_summary


@click.command()
@click.argument("path", type=click.Path(exists=True, dir_okay=False, readable=True))
@click.option("--head", "head_n", default=5, show_default=True, help="Number of head rows to show.")
@click.option("--tail", "tail_n", default=5, show_default=True, help="Number of tail rows to show.")
def main(path: str, head_n: int, tail_n: int) -> None:
    """Instant terminal snapshot of a CSV file: shape and head/tail rows."""
    console = Console()
    try:
        summary = analyze_csv(
            path,
            head_n=head_n,
            tail_n=tail_n,
        )
    except OSError as exc:
        console.print(f"[bold red]Could not read file:[/bold red] {exc}")
        sys.exit(1)

    render_summary(console, summary)


if __name__ == "__main__":
    main()
