"""
One piece of copy for one product: builds the messages, asks the text model for JSON that matches the Draft schema,
retries once with the next seed when the answer cannot be read (the same seed would only repeat the same broken
answer), moves hashtags the model left in the text of a post into their own
field, and runs the quality checks. An option set to None is dropped, which is how a caller turns the fixed seed off.
An answer that fails twice is returned with an error instead of raising, so a batch never stops on one bad line.
"""

import json
import time

from pydantic import ValidationError

from marketer.llm import LLM
from marketer.prompts import messages
from marketer.quality import run_checks
from marketer.schema import Draft, Generation, Product, draft_schema, move_hashtags


def ask(llm: LLM, chat: list[dict], with_hashtags: bool, options: dict | None) -> tuple[Draft | None, str | None]:
    schema = draft_schema(with_hashtags)
    error = None
    for attempt in range(2):
        tried = (
            options
            if attempt == 0 or not options or options.get("seed") is None
            else {
                **options,
                "seed": options["seed"] + attempt,
            }
        )
        raw = llm.chat(chat, options=tried, format=schema)
        try:
            draft = Draft.model_validate(json.loads(raw))
            if with_hashtags:
                draft = move_hashtags(draft)
            if draft.text:
                return draft, None
            error = "empty text"
        except (json.JSONDecodeError, ValidationError) as problem:
            error = f"invalid JSON after {attempt + 1} attempts: {str(problem).splitlines()[0]}"
    return None, error


def generate(
    llm: LLM,
    product: Product,
    kind: str,
    voice: str = "casual",
    lang: str | None = None,
    options: dict | None = None,
) -> Generation:
    settings = llm.settings
    lang = lang or product.lang
    merged = {**settings.generation, **(options or {})}
    used = {key: value for key, value in merged.items() if value is not None}
    started = time.perf_counter()
    chat = messages(product, kind, voice, lang, settings.limits, settings.forbidden_words)
    draft, error = ask(llm, chat, kind == "post", used)
    checks = run_checks(product, kind, lang, draft, settings.limits, settings.forbidden_words) if draft else []
    return Generation(
        product=product.name,
        format=kind,
        voice=voice,
        lang=lang,
        text=draft.text if draft else "",
        hashtags=draft.hashtags if draft else [],
        model=settings.text_model,
        latency_s=time.perf_counter() - started,
        checks=checks,
        error=error,
        options=used,
    )
