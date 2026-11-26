"""
The parameter experiment for the report: sends the same request to the text model with different Ollama options and
measures how the copy changes (length, type-token ratio, distinct-2, exclamation marks, repeated word triples and how
many runs differ). The seed is off unless a test is about the seed, so the natural variation of the model shows.
Writes examples/parameters/parameters.json and a Markdown summary with the numbers of this run.
"""

import json
import time
from contextlib import suppress

from pydantic import ValidationError

from marketer.config import ROOT
from marketer.metrics import summary
from marketer.products import read_products
from marketer.prompts import messages
from marketer.schema import Draft, draft_schema
from marketer.service import Creator

OUTPUT = ROOT / "examples" / "parameters"
RUNS = 5


def texts(creator: Creator, product, kind: str, options: dict, runs: int = RUNS) -> list[str]:
    return [creator.write(product, kind, options={"seed": None, **options}).full_text() for _ in range(runs)]


def measured(creator: Creator, product, kind: str, options: dict, runs: int = RUNS) -> dict:
    outputs = texts(creator, product, kind, options, runs)
    return {**summary(outputs), "examples": outputs[:3]}


def main() -> None:
    creator = Creator()
    products = {product.id: product for product in read_products(creator.settings.path("products"))}
    pl, en = products["4"], products["14"]
    base = {key: value for key, value in creator.settings.generation.items() if key != "seed"}
    results: dict = {"model": creator.settings.text_model, "runs": RUNS, "product_pl": pl.name, "product_en": en.name}

    results["temperature"] = {str(t): measured(creator, pl, "post", {"temperature": t}) for t in (0.1, 0.8, 1.5)}
    results["top_p"] = {str(p): measured(creator, pl, "slogan", {"temperature": 1.0, "top_p": p}) for p in (0.2, 1.0)}
    results["top_k"] = {str(k): measured(creator, pl, "slogan", {"temperature": 1.0, "top_k": k}) for k in (1, 100)}
    results["repeat_penalty"] = {
        str(r): measured(creator, en, "description", {"temperature": 0.8, "repeat_penalty": r}, 4) for r in (1.0, 1.6)
    }

    fixed = [creator.write(pl, "slogan", options={"temperature": 0.9, "seed": 42}).text for _ in range(3)]
    free = [creator.write(pl, "slogan", options={"temperature": 0.9, "seed": None}).text for _ in range(3)]
    results["seed"] = {"with seed 42": len(set(fixed)), "without seed": len(set(free)), "fixed": fixed, "free": free}

    short = creator.write(pl, "post", options={"num_predict": 20, "seed": 42})
    results["num_predict"] = {"20 tokens": {"error": short.error, "text": short.text}}

    chat = messages(en, "slogan", "casual", "en", creator.settings.limits, creator.settings.forbidden_words)
    results["num_ctx"] = {}
    for size in (2048, 8192):
        options = {**base, "num_ctx": size, "seed": 42}
        creator.llm.chat(chat, options=options, format=draft_schema(False))
        started = time.perf_counter()
        creator.llm.chat(chat, options=options, format=draft_schema(False))
        results["num_ctx"][str(size)] = round(time.perf_counter() - started, 2)

    free_prompt = [{"role": "user", "content": f"Write one short, excited slogan for: {en.name}. Only the slogan."}]
    results["stop"] = {
        "without stop": creator.llm.chat(free_prompt, options={**base, "seed": 42}).strip(),
        "with stop": creator.llm.chat(free_prompt, options={**base, "seed": 42, "stop": ["!"]}).strip(),
    }

    sample = list(products.values())[:5]
    results["format"] = {}
    for name, schema in (("none", None), ("json", "json"), ("schema", draft_schema(False))):
        valid = 0
        for product in sample:
            chat = messages(product, "slogan", "casual", product.lang, creator.settings.limits, [])
            raw = creator.llm.chat(chat, options={**base, "seed": 42}, format=schema)
            with suppress(json.JSONDecodeError, ValidationError):
                valid += bool(Draft.model_validate(json.loads(raw)).text)
        results["format"][name] = {"valid": valid, "of": len(sample), "last": raw[:160]}

    OUTPUT.mkdir(parents=True, exist_ok=True)
    (OUTPUT / "parameters.json").write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    (OUTPUT / "README.md").write_text(markdown(results), encoding="utf-8")
    print(markdown(results))


def markdown(r: dict) -> str:
    rows = ["| Test | Setting | Different outputs | Words | TTR | Distinct-2 | ! per text | Repeated triples |"]
    rows.append("| --- | --- | --- | --- | --- | --- | --- | --- |")
    for test in ("temperature", "top_p", "top_k", "repeat_penalty"):
        for value, s in r[test].items():
            rows.append(
                f"| {test} | {value} | {s['distinct_outputs']}/{s['runs']} | {s['words']} | {s['ttr']} | "
                f"{s['distinct_2']} | {s['exclamations']} | {s['repeated_triples']} |"
            )
    fmt, stop = r["format"], r["stop"]
    return "\n".join(
        [
            "# Parameter experiment",
            "",
            f"Output of `python scripts/parameter_experiment.py` with `{r['model']}`; raw answers in "
            "[parameters.json](parameters.json). The seed is off except in the seed test. Temperature uses a Polish "
            f"post for {r['product_pl']}, top_p and top_k a Polish slogan, repeat_penalty an English description for "
            f"{r['product_en']}.",
            "",
            *rows,
            "",
            "| Other test | Result |",
            "| --- | --- |",
            f"| seed, 3 slogans at temperature 0.9 | with seed 42: {r['seed']['with seed 42']} different of 3; "
            f"without seed: {r['seed']['without seed']} of 3 |",
            f"| num_predict 20 on a post | error: {r['num_predict']['20 tokens']['error']} |",
            f"| num_ctx 2048 / 8192, short prompt, second call | {r['num_ctx']['2048']} s / {r['num_ctx']['8192']} s |",
            f"| stop ['!'] on a free-text slogan | without: {stop['without stop']!r}; with: {stop['with stop']!r} |",
            f"| format none / json / schema, 5 slogans | readable answers: {fmt['none']['valid']} / "
            f"{fmt['json']['valid']} / {fmt['schema']['valid']} of 5 |",
            "",
        ]
    )


if __name__ == "__main__":
    main()
