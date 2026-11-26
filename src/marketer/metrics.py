"""
Simple measures of writing style used by the parameter experiment and the Parameters tab: length, type-token ratio
(share of different words), distinct-2 (share of different word pairs), exclamation marks, emoji, repeated word
triples and how many of several runs differ. Lab 1 used the same measures to compare temperatures in GPT-2.
"""

import re
from collections import Counter

from marketer.quality import words

EMOJI = re.compile("[\U0001f300-\U0001faff☀-➿]")


def type_token_ratio(tokens: list[str]) -> float:
    return len(set(tokens)) / len(tokens) if tokens else 0.0


def distinct_2(tokens: list[str]) -> float:
    pairs = list(zip(tokens, tokens[1:], strict=False))
    return len(set(pairs)) / len(pairs) if pairs else 0.0


def repeated_triples(tokens: list[str]) -> int:
    counts = Counter(zip(tokens, tokens[1:], tokens[2:], strict=False))
    return sum(count - 1 for count in counts.values() if count > 1)


def style(text: str) -> dict:
    tokens = words(text)
    return {
        "words": len(tokens),
        "chars": len(text),
        "ttr": round(type_token_ratio(tokens), 3),
        "distinct_2": round(distinct_2(tokens), 3),
        "exclamations": text.count("!"),
        "emoji": len(EMOJI.findall(text)),
        "repeated_triples": repeated_triples(tokens),
    }


def summary(texts: list[str]) -> dict:
    rows = [style(text) for text in texts]
    if not rows:
        return {}
    keys = rows[0].keys()
    averages = {key: round(sum(row[key] for row in rows) / len(rows), 2) for key in keys}
    return {**averages, "runs": len(texts), "distinct_outputs": len(set(texts))}
