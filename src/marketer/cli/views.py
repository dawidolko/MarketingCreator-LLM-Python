"""
Rich output of the CLI: the panel of one piece of copy with its checks, the panel of what the vision model saw, the
results table and a progress bar that any loop over products can use. The console records its output, which is how
the screenshots in the report are made.
"""

from rich.console import Console, Group
from rich.panel import Panel
from rich.progress import BarColumn, MofNCompleteColumn, Progress, TextColumn, TimeElapsedColumn
from rich.table import Table
from rich.text import Text

from marketer.schema import Generation
from marketer.vision import Seen

console = Console(record=True, width=100)

FORMAT_TITLES = {"headline": "Headline", "slogan": "Slogan", "description": "Description", "post": "Post"}


def checks_line(result: Generation) -> Text:
    line = Text()
    for check in result.checks:
        line.append("✓ " if check.passed else "✗ ", style="green" if check.passed else "bold red")
        line.append(check.name, style="" if check.passed else "red")
        if not check.passed and check.detail:
            line.append(f" ({check.detail})", style="dim")
        line.append("   ")
    return line


def copy_panel(result: Generation) -> Panel:
    body = [Text(result.text or "-", style="bold")]
    if result.hashtags:
        body.append(Text(" ".join(result.hashtags), style="cyan"))
    if result.error:
        body.append(Text(result.error, style="yellow"))
    body += [Text(), checks_line(result)]
    footer = Text(
        f"{result.product} · {result.voice} · {result.lang} · {result.model} · {result.latency_s:.1f} s", style="dim"
    )
    border = "green" if result.passed else "yellow"
    title = FORMAT_TITLES.get(result.format, result.format)
    return Panel(Group(*body, Text(), footer), title=title, border_style=border, expand=False, width=96)


def seen_panel(seen: Seen) -> Panel:
    grid = Table.grid(padding=(0, 2))
    grid.add_column(style="dim", justify="right")
    grid.add_column()
    grid.add_row("product", seen.name)
    grid.add_row("category", seen.category)
    grid.add_row("colours", ", ".join(seen.colours))
    grid.add_row("features", "; ".join(seen.features))
    grid.add_row("use", seen.use)
    return Panel(grid, title="Seen in the photo", border_style="magenta", expand=False, width=96)


def results_table(table, limit: int | None = None) -> Table:
    view = Table(header_style="bold")
    for column, width in (("product", 26), ("format", 11), ("ok", 3), ("text", 54)):
        view.add_column(column, max_width=width, overflow="ellipsis", no_wrap=column != "text")
    rows = table if limit is None else table.head(limit)
    for row in rows.itertuples():
        ok = Text("✓", style="green") if row.passed else Text("✗", style="red")
        view.add_row(str(row.product), str(row.format), ok, str(row.text))
    return view


def progress_bar(description: str):
    def track(items):
        items = list(items)
        with Progress(
            TextColumn(description),
            BarColumn(),
            MofNCompleteColumn(),
            TimeElapsedColumn(),
            console=console,
            transient=True,
        ) as progress:
            task = progress.add_task(description, total=len(items))
            for item in items:
                yield item
                progress.advance(task)

    return track
