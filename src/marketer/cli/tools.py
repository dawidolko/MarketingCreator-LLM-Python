"""
Commands around the app: check the connection and the models, compare parameter settings on one product, start the
web app.
"""

import typer
from rich.table import Table

from marketer.cli.views import console, progress_bar
from marketer.metrics import summary
from marketer.products import read_products
from marketer.service import Creator

HELP = {
    "check": "Check the connection to Ollama and that the models are pulled.",
    "compare": "Write the same copy several times with two settings of one parameter and compare the style.",
    "web": "Start the web app (Gradio).",
}


def check() -> None:
    creator = Creator()
    settings = creator.settings
    console.print(f"Ollama: [bold]{settings.ollama_host}[/]")
    try:
        available = creator.llm.models()
    except Exception as problem:
        console.print(f"[red]cannot reach Ollama:[/] {problem}")
        raise typer.Exit(1) from problem
    missing = creator.llm.missing_models()
    view = Table()
    for column in ("role", "model", "status"):
        view.add_column(column)
    for role, name in (("text", settings.text_model), ("vision", settings.vision_model)):
        view.add_row(role, name, f"[red]missing: ollama pull {name}[/]" if name in missing else "[green]ready[/]")
    console.print(view)
    console.print(f"{len(available)} models available, products: {len(read_products(settings.path('products')))}")
    if missing:
        raise typer.Exit(1)


def compare(
    parameter: str = typer.Argument("temperature", help="temperature, top_p, top_k or repeat_penalty."),
    low: float = typer.Option(0.2, help="First value."),
    high: float = typer.Option(1.3, help="Second value."),
    product_id: str = typer.Option("1", "--id", help="Product id from data/products.csv."),
    kind: str = typer.Option("slogan", "--format", "-f", help="headline, slogan, description or post."),
    runs: int = typer.Option(4, help="Runs per value."),
) -> None:
    creator = Creator()
    product = {item.id: item for item in read_products(creator.settings.path("products"))}[product_id]
    view = Table(header_style="bold", title=f"{parameter}: {low} vs {high} · {product.name} · {kind} · no seed")
    for column in ("value", "distinct", "words", "ttr", "distinct-2", "!", "example"):
        view.add_column(column, overflow="fold")
    for value in (low, high):
        number = int(value) if parameter == "top_k" else value
        options = {parameter: number, "seed": None}
        texts = [
            creator.write(product, kind, options=options).full_text() for _ in progress_bar(str(value))(range(runs))
        ]
        stats = summary(texts)
        view.add_row(
            str(number),
            f"{stats['distinct_outputs']}/{runs}",
            str(stats["words"]),
            str(stats["ttr"]),
            str(stats["distinct_2"]),
            str(stats["exclamations"]),
            texts[0],
        )
    console.print(view)


def web(
    host: str = typer.Option("127.0.0.1", help="Address to listen on (0.0.0.0 in Docker)."),
    port: int = typer.Option(7870, help="Port of the web app."),
) -> None:
    from marketer.web import build, launch_options

    build().launch(server_name=host, server_port=port, **launch_options())


def register(app: typer.Typer) -> None:
    for command in (check, compare, web):
        app.command(help=HELP[command.__name__])(command)
