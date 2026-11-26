"""
The automation part: every chosen format for every product of a file, in each product's own language, with one
progress callback so the CLI and the web app can show a bar. The output is a table (one row per piece of copy) that
report.py turns into a CSV, a Markdown catalogue, a text report and a chart.
"""

from collections.abc import Callable, Iterable

import pandas as pd

from marketer.generate import generate
from marketer.llm import LLM
from marketer.schema import Generation, Product

COLUMNS = ["product", "format", "voice", "lang", "text", "hashtags", "passed", "failed_checks", "latency_s"]


def run_batch(
    llm: LLM,
    products: list[Product],
    kinds: list[str],
    voice: str = "casual",
    progress: Callable[[Iterable], Iterable] = iter,
) -> tuple[pd.DataFrame, list[Generation]]:
    jobs = [(product, kind) for product in products for kind in kinds]
    results = [generate(llm, product, kind, voice) for product, kind in progress(jobs)]
    return pd.DataFrame([result.row() for result in results], columns=COLUMNS), results
