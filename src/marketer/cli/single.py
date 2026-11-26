"""
Commands for one product: write copy for a product from the CSV file or one typed on the command line, and write copy
from a product photo.
"""

from pathlib import Path

import typer

from marketer.cli.views import console, copy_panel, seen_panel
from marketer.products import read_products
from marketer.schema import FORMATS, Product
from marketer.service import Creator

HELP = {
    "write": "Write copy for one product: from the products file (--id) or typed (--name, --features).",
    "image": "Describe a product photo with the vision model, then write copy from the description.",
}


def pick_product(creator: Creator, product_id: str | None, name: str | None, features: str, keyword: str, lang: str):
    if name:
        return Product(name=name, features=features, keyword=keyword, lang=lang)
    products = {product.id: product for product in read_products(creator.settings.path("products"))}
    if product_id not in products:
        raise typer.BadParameter(f"no product with id {product_id}; ids: {', '.join(products)}")
    return products[product_id]


def write(
    product_id: str = typer.Option("1", "--id", help="Product id from data/products.csv."),
    name: str = typer.Option(None, "--name", help="A product typed here instead of one from the file."),
    features: str = typer.Option("", "--features", help="Features of a typed product, separated by semicolons."),
    keyword: str = typer.Option("", "--keyword", help="Keyword the copy must contain."),
    kind: str = typer.Option("all", "--format", "-f", help="headline, slogan, description, post or all."),
    voice: str = typer.Option("casual", "--voice", "-v", help="formal, casual or playful."),
    lang: str = typer.Option(None, "--lang", "-l", help="pl or en; the product's own language by default."),
) -> None:
    creator = Creator()
    product = pick_product(creator, product_id, name, features, keyword, lang or "pl")
    for item in FORMATS if kind == "all" else (kind,):
        console.print(copy_panel(creator.write(product, item, voice, lang)))


def image(
    path: Path = typer.Argument(..., exists=True, dir_okay=False, help="A product photo."),
    kind: str = typer.Option("description", "--format", "-f", help="headline, slogan, description or post."),
    voice: str = typer.Option("casual", "--voice", "-v", help="formal, casual or playful."),
    lang: str = typer.Option("pl", "--lang", "-l", help="pl or en."),
) -> None:
    seen, result = Creator().from_image(path, kind, voice, lang)
    console.print(seen_panel(seen))
    console.print(copy_panel(result))


def register(app: typer.Typer) -> None:
    for command in (write, image):
        app.command(help=HELP[command.__name__])(command)
