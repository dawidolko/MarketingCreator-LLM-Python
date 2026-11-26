"""
Commands for many pieces of copy: batch writes the chosen formats for every product of a file and saves the CSV, the
Markdown catalogue, the report and the chart; campaign writes variants of one format for one product.
"""

from pathlib import Path

import typer
from rich.table import Table

from marketer.batch import run_batch
from marketer.campaign import run_campaign
from marketer.cli.views import console, progress_bar, results_table
from marketer.products import read_products
from marketer.report import pass_rates, save_outputs
from marketer.schema import FORMATS
from marketer.service import Creator

HELP = {
    "batch": "Write the chosen formats for every product of a CSV file; save CSV, catalogue, report and chart.",
    "campaign": "Write variants of one format for one product across brand voices and temperatures.",
}


def batch(
    source: Path = typer.Argument(Path("data/products.csv"), exists=True, dir_okay=False, help="CSV with products."),
    output: Path = typer.Option(Path("out/batch"), "--output", "-o", help="Folder for the results."),
    formats: str = typer.Option(",".join(FORMATS), "--formats", help="Comma-separated formats."),
    voice: str = typer.Option("casual", "--voice", "-v", help="formal, casual or playful."),
    limit: int = typer.Option(0, "--limit", help="Only the first N products (0 = all)."),
) -> None:
    creator = Creator()
    products = read_products(source)
    products = products[:limit] if limit else products
    kinds = [kind.strip() for kind in formats.split(",") if kind.strip()]
    table, _ = run_batch(creator.llm, products, kinds, voice, progress_bar(f"writing ({len(products)} products)"))
    paths = save_outputs(table, output, source.name, creator.settings.text_model)
    console.print(results_table(table, limit=12))
    rates = pass_rates(table)
    console.print(
        "pass rate: "
        + ", ".join(f"{kind} {row.pass_rate:.0%}" for kind, row in rates.iterrows())
        + f" · all {table['passed'].mean():.0%} · {table['latency_s'].mean():.2f} s per piece"
    )
    for path in paths.values():
        console.print(f"[green]saved[/] {path}")


def campaign(
    product_id: str = typer.Option("1", "--id", help="Product id from data/products.csv."),
    kind: str = typer.Option("slogan", "--format", "-f", help="headline, slogan, description or post."),
    output: Path = typer.Option(Path("out/campaign.csv"), "--output", "-o", help="Where to write the CSV."),
) -> None:
    creator = Creator()
    products = {product.id: product for product in read_products(creator.settings.path("products"))}
    product = products[product_id]
    table, _ = run_campaign(creator.llm, product, kind, progress=progress_bar("variants"))
    output.parent.mkdir(parents=True, exist_ok=True)
    table.to_csv(output, index=False)
    view = Table(header_style="bold", title=f"{product.name} · {kind}")
    for column in ("#", "voice", "temp", "ok", "words", "ttr", "text"):
        view.add_column(column, overflow="fold")
    for index, row in enumerate(table.itertuples(), start=1):
        view.add_row(
            str(index),
            row.voice,
            str(row.temperature),
            "✓" if row.passed else "✗",
            str(row.words),
            str(row.ttr),
            f"{row.text} {row.hashtags}".strip(),
        )
    console.print(view)
    console.print(f"[green]saved[/] {output}")


def register(app: typer.Typer) -> None:
    for command in (batch, campaign):
        app.command(help=HELP[command.__name__])(command)
