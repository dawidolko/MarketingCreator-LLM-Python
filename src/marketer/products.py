"""
Reading products from a CSV file (id, name, category, features separated by semicolons, audience, keyword, lang).
Only `name` is required; a missing id gets the row number.
"""

from pathlib import Path

import pandas as pd

from marketer.schema import Product


def read_products(path: Path) -> list[Product]:
    frame = pd.read_csv(path, dtype=str, keep_default_na=False)
    if "name" not in frame.columns:
        raise ValueError(f"{path.name} needs a 'name' column")
    products = []
    for index, row in enumerate(frame.to_dict("records"), start=1):
        row = {key: value for key, value in row.items() if value != ""}
        row.setdefault("id", str(index))
        products.append(Product.model_validate(row))
    return products
