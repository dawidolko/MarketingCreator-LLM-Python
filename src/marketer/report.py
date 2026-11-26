"""
Output files of a batch: the CSV of every piece of copy, a Markdown catalogue grouped by product that a shop can paste
from, a plain-text report with the pass rate of each check and format, and an SVG chart of those pass rates.
"""

from datetime import datetime
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from marketer.schema import FORMATS

FORMAT_TITLES = {"headline": "Headline", "slogan": "Slogan", "description": "Description", "post": "Post"}


def pass_rates(table: pd.DataFrame) -> pd.DataFrame:
    rates = (
        table.groupby("format")["passed"].agg(["mean", "count"]).reindex([f for f in FORMATS if f in set(table.format)])
    )
    return rates.rename(columns={"mean": "pass_rate", "count": "pieces"})


def check_failures(table: pd.DataFrame) -> dict[str, int]:
    counts: dict[str, int] = {}
    for value in table["failed_checks"].fillna(""):
        for name in filter(None, str(value).split(";")):
            counts[name] = counts.get(name, 0) + 1
    return dict(sorted(counts.items(), key=lambda item: -item[1]))


def catalogue(table: pd.DataFrame) -> str:
    lines = ["# Product copy catalogue", ""]
    for product, rows in table.groupby("product", sort=False):
        lines += [f"## {product}", ""]
        for row in rows.itertuples():
            mark = "" if row.passed else f" _(check: {row.failed_checks})_"
            lines.append(f"**{FORMAT_TITLES.get(row.format, row.format)}**{mark}")
            lines.append("")
            lines.append(str(row.text))
            if row.hashtags:
                lines.append("")
                lines.append(str(row.hashtags))
            lines.append("")
    return "\n".join(lines)


def build_report(table: pd.DataFrame, source: str, model: str) -> str:
    rates = pass_rates(table)
    lines = [
        "MARKETING COPY REPORT",
        "=" * 60,
        f"Source file:   {source}",
        f"Model:         {model}",
        f"Created:       {datetime.now():%Y-%m-%d %H:%M}",
        f"Products:      {table['product'].nunique()}",
        f"Pieces:        {len(table)}",
        f"Passed checks: {int(table['passed'].sum())} ({table['passed'].mean():.0%})",
        "",
        "Pass rate per format",
        "-" * 60,
    ]
    lines += [f"  {kind:<12}{row.pass_rate:>6.0%}  of {int(row.pieces)}" for kind, row in rates.iterrows()]
    lines += ["", "Failed checks", "-" * 60]
    lines += [f"  {name:<12}{count:>4}" for name, count in check_failures(table).items()] or ["  none"]
    lines += ["", f"Average time per piece: {table['latency_s'].mean():.2f} s"]
    return "\n".join(lines) + "\n"


def save_outputs(table: pd.DataFrame, folder: Path, source: str, model: str, stem: str = "copy") -> dict[str, Path]:
    folder.mkdir(parents=True, exist_ok=True)
    paths = {
        "csv": folder / f"{stem}.csv",
        "catalogue": folder / f"{stem}_catalogue.md",
        "report": folder / f"{stem}_report.txt",
        "chart": folder / f"{stem}_chart.svg",
    }
    table.to_csv(paths["csv"], index=False)
    paths["catalogue"].write_text(catalogue(table), encoding="utf-8")
    paths["report"].write_text(build_report(table, source, model), encoding="utf-8")
    save_chart(table, paths["chart"], f"Quality checks for {source}")
    return paths


def save_chart(table: pd.DataFrame, path: Path, title: str) -> Path:
    rates = pass_rates(table)
    failures = check_failures(table)
    figure, (left, right) = plt.subplots(1, 2, figsize=(10, 4), gridspec_kw={"width_ratios": [3, 2]})
    left.bar(rates.index, rates["pass_rate"] * 100, color="#ff5a5f")
    left.set_ylim(0, 105)
    left.set_ylabel("% passed")
    left.set_title("Pieces that pass every check")
    names = list(failures) or ["none"]
    right.barh(names, [failures.get(name, 0) for name in names], color="#7c5cff")
    right.invert_yaxis()
    right.set_title("Failed checks")
    right.xaxis.get_major_locator().set_params(integer=True)
    for axis in (left, right):
        axis.spines[["top", "right"]].set_visible(False)
    for bar in left.patches:
        left.annotate(
            f"{bar.get_height():.0f}%", (bar.get_x() + bar.get_width() / 2, bar.get_height()), ha="center", va="bottom"
        )
    figure.suptitle(title)
    figure.tight_layout()
    path.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(path)
    plt.close(figure)
    return path
