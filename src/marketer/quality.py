"""
Automatic checks of a piece of copy, run on every generation: the length limits of its format, the required keyword,
the forbidden phrases, the language and, for a post, the number of hashtags. The keyword check compares word stems,
so "kubek termiczny" is found in "kubka termicznego". They are deliberately simple rules, so a failed check always
says exactly what to fix; whether the copy is good still needs a person.
"""

import re
import unicodedata

from marketer.schema import Check, Draft, Product

WORD = re.compile(r"[^\W\d_]+(?:[-'][^\W\d_]+)*", re.UNICODE)
POLISH_LETTERS = set("ąćęłńóśźż")
POLISH_WORDS = {"i", "w", "z", "na", "do", "się", "jest", "dla", "to", "że", "nie", "od", "jak", "twój", "twoja", "po"}
ENGLISH_WORDS = {"the", "and", "for", "with", "your", "you", "is", "of", "to", "a", "it", "this", "on", "in", "our"}


def words(text: str) -> list[str]:
    return WORD.findall(text.lower())


def fold(text: str) -> str:
    text = text.lower().replace("ł", "l")
    return "".join(char for char in unicodedata.normalize("NFKD", text) if not unicodedata.combining(char))


def detect_language(text: str) -> str:
    tokens = words(text)
    polish = sum(token in POLISH_WORDS for token in tokens) + 2 * sum(char in POLISH_LETTERS for char in text.lower())
    english = sum(token in ENGLISH_WORDS for token in tokens)
    return "pl" if polish >= english else "en"


def stem(word: str) -> str:
    return word[: max(3, len(word) - 2)]


def keyword_present(text: str, keyword: str) -> bool:
    found = [fold(token) for token in words(text)]
    return all(any(token.startswith(stem(fold(part))) for token in found) for part in words(keyword))


def length_check(kind: str, draft: Draft, limits: dict) -> Check:
    rule = limits.get(kind, {})
    if "max_chars" in rule:
        size, low, high, unit = len(draft.text), rule.get("min_chars", 0), rule["max_chars"], "characters"
    else:
        size, low, high, unit = len(words(draft.text)), rule.get("min_words", 0), rule.get("max_words", 10_000), "words"
    return Check(name="length", passed=low <= size <= high, detail=f"{size} {unit}, allowed {low}-{high}")


def run_checks(product: Product, kind: str, lang: str, draft: Draft, limits: dict, forbidden: list[str]) -> list[Check]:
    checks = [length_check(kind, draft, limits)]
    if product.keyword and kind != "slogan":
        found = keyword_present(draft.text, product.keyword)
        checks.append(Check(name="keyword", passed=found, detail=product.keyword))
    hits = [phrase for phrase in forbidden if fold(phrase) in fold(draft.text)]
    checks.append(Check(name="forbidden", passed=not hits, detail=", ".join(hits)))
    if len(words(draft.text)) >= 4:
        found = detect_language(draft.text)
        checks.append(Check(name="language", passed=found == lang, detail=f"detected {found}"))
    if kind == "post":
        rule = limits.get("post", {})
        count = len(draft.hashtags)
        ok = rule.get("min_hashtags", 0) <= count <= rule.get("max_hashtags", 99)
        checks.append(Check(name="hashtags", passed=ok, detail=f"{count} hashtags"))
    return checks
