"""
HTML pieces shared by the tabs: the header, the card of one piece of copy with its checks, the card of what the vision
model saw, the statistics tiles and the parameter comparison. Their own labels carry both interface languages (see
i18n.py). All text that comes from a model or a user is escaped. Files a visitor downloads go to a fresh random
folder per request, so two people using the app at once never see or overwrite each other's results.
"""

from html import escape
from pathlib import Path
from uuid import uuid4

import pandas as pd

from marketer.schema import Generation
from marketer.vision import Seen
from marketer.web.i18n import both

FORMAT_NAMES = {
    "headline": ("Ad headline", "Hasło reklamowe"),
    "slogan": ("Slogan", "Slogan"),
    "description": ("Product description", "Opis produktu"),
    "post": ("Social media post", "Post do mediów społecznościowych"),
}


def private_folder(output_dir: Path) -> Path:
    folder = output_dir / "web" / uuid4().hex
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def two(english: str, polish: str) -> str:
    return f'<span class="t-en">{escape(english)}</span><span class="t-pl">{escape(polish)}</span>'


def header(models: list[tuple[str, str]], missing: list[str] | None, products: int) -> str:
    chips = "".join(
        f'<span class="chip model"><small>{both(f"role.{role}")}</small>{escape(name)}</span>' for role, name in models
    )
    if missing is None:
        status = f'<span class="status down">{both("hero.down")}</span>'
    elif missing:
        status = f'<span class="status warn">{both("hero.missing")}: {escape(", ".join(missing))}</span>'
    else:
        status = f'<span class="status up">{both("hero.up")}</span>'
    return (
        f'<div class="hero"><div class="hero-text"><h1>Marketing Creator</h1><p>{both("hero.text")}</p></div>'
        f'<div class="hero-side">{status}<div class="chips">{chips}</div></div></div>'
    )


def check_chips(result: Generation) -> str:
    chips = "".join(
        f'<span class="chip check {"ok" if check.passed else "bad"}" title="{escape(check.detail)}">'
        f"{'✓' if check.passed else '✗'} {escape(check.name)}</span>"
        for check in result.checks
    )
    return f'<div class="chips">{chips}</div>'


def copy_card(result: Generation) -> str:
    state = "pass" if result.passed else "fail"
    english, polish = FORMAT_NAMES[result.format]
    parts = [
        f'<div class="copy {state}"><div class="copy-head"><span class="badge">{two(english, polish)}</span>'
        f'<span class="meta">{escape(result.voice)} · {escape(result.lang)} · {result.latency_s:.1f} s</span></div>'
    ]
    if result.text:
        parts.append(f'<p class="copy-text">{escape(result.text)}</p>')
    if result.hashtags:
        parts.append(f'<p class="hashtags">{escape(" ".join(result.hashtags))}</p>')
    if result.error:
        parts.append(f'<p class="note">{escape(result.error)}</p>')
    parts.append(check_chips(result))
    failed = [f"{check.name}: {check.detail}" for check in result.checks if not check.passed and check.detail]
    if failed:
        parts.append(f'<p class="note">{escape(" · ".join(failed))}</p>')
    parts.append("</div>")
    return "".join(parts)


def cards(results: list[Generation]) -> str:
    return f'<div class="cards">{"".join(copy_card(result) for result in results)}</div>'


def seen_card(seen: Seen) -> str:
    rows = [
        (both("seen.colours"), ", ".join(seen.colours)),
        (both("seen.features"), "; ".join(seen.features)),
        (both("seen.use"), seen.use),
    ]
    body = "".join(f"<tr><td>{label}</td><td>{escape(value)}</td></tr>" for label, value in rows if value)
    return (
        f'<div class="seen"><span class="label">{both("seen")}</span><h3>{escape(seen.name)}'
        f" <small>{escape(seen.category)}</small></h3><table>{body}</table></div>"
    )


def stats_tiles(table: pd.DataFrame) -> str:
    tiles = [
        (both("tile.products"), table["product"].nunique(), ""),
        (both("tile.pieces"), len(table), ""),
        (both("tile.passed"), f"{table['passed'].mean():.0%}", "accent"),
        (both("tile.seconds"), f"{table['latency_s'].mean():.1f}", ""),
    ]
    body = "".join(f'<div class="tile {kind}"><b>{value}</b><span>{name}</span></div>' for name, value, kind in tiles)
    return f'<div class="tiles">{body}</div>'


def comparison(parameter: str, rows: list[tuple[str, dict, list[str]]]) -> str:
    metrics = [
        ("distinct_outputs", "params.distinct"),
        ("words", "params.words"),
        ("ttr", "params.ttr"),
        ("distinct_2", "params.d2"),
        ("exclamations", "params.excl"),
    ]
    columns = []
    for value, stats, texts in rows:
        lines = "".join(f"<tr><td>{both(key)}</td><td><b>{stats[metric]}</b></td></tr>" for metric, key in metrics)
        samples = "".join(f"<li>{escape(sample)}</li>" for sample in texts)
        columns.append(
            f'<div class="compare-col"><span class="badge">{escape(parameter)} = {escape(value)}</span>'
            f"<table>{lines}</table><ol>{samples}</ol></div>"
        )
    return f'<div class="compare">{"".join(columns)}</div>'
