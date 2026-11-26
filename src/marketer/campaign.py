"""
A campaign for one product: several variants of one format across the three brand voices and two temperatures, each
checked and measured, then ranked so the variants that pass every check and read most varied come first. Each variant
has its own seed, so the six differ and a rerun gives the same six. The ranking only sorts; a person chooses.
"""

from collections.abc import Callable, Iterable

import pandas as pd

from marketer.generate import generate
from marketer.llm import LLM
from marketer.metrics import style
from marketer.schema import VOICES, Generation, Product

TEMPERATURES = (0.4, 1.0)


def run_campaign(
    llm: LLM,
    product: Product,
    kind: str,
    voices: tuple[str, ...] = VOICES,
    temperatures: tuple[float, ...] = TEMPERATURES,
    progress: Callable[[Iterable], Iterable] = iter,
) -> tuple[pd.DataFrame, list[Generation]]:
    jobs = [(voice, temperature) for voice in voices for temperature in temperatures]
    results = [
        generate(llm, product, kind, voice, options={"temperature": t, "seed": 42 + index})
        for index, (voice, t) in enumerate(progress(jobs))
    ]
    rows = []
    for (voice, temperature), result in zip(jobs, results, strict=True):
        measured = style(result.full_text())
        rows.append(
            {
                "voice": voice,
                "temperature": temperature,
                "text": result.text,
                "hashtags": " ".join(result.hashtags),
                "passed": result.passed,
                "words": measured["words"],
                "ttr": measured["ttr"],
                "exclamations": measured["exclamations"],
                "latency_s": round(result.latency_s, 2),
            }
        )
    table = pd.DataFrame(rows).sort_values(["passed", "ttr"], ascending=[False, False], kind="stable")
    return table.reset_index(drop=True), results
