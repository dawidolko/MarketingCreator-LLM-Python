"""
Every prompt of the app: the copywriter system prompt, the description of each format with its length limits, the
three brand voices, the language rule and the image description prompt. The product facts and the format rules go into
the user message, so one system prompt serves every format and language.
"""

import json

from marketer.schema import Product

SYSTEM = """You are an experienced copywriter for a small online shop. You write short marketing copy for one product
at a time: ad headlines, slogans, product descriptions and social media posts.

Rules:
- Use only the facts given about the product. Never invent prices, discounts, awards, certificates or statistics.
- Never use these phrases or anything like them: {forbidden}.
- Write in the requested language only, with correct grammar and natural wording for a native speaker.
- Keep the requested brand voice and the length limits.
- Answer with JSON only."""

FORMATS = {
    "headline": "an ad headline: one line, {min_chars}-{max_chars} characters, no full stop at the end",
    "slogan": "a slogan: {min_words}-{max_words} words, easy to remember, no hashtags",
    "description": "a product description for the shop page: {min_words}-{max_words} words, in 2-4 sentences, "
    "naming the main features and who it is for",
    "post": "a social media post: {min_words}-{max_words} words, a hook in the first sentence, a short call to "
    "action at the end, and {min_hashtags}-{max_hashtags} relevant hashtags in the hashtags field (not in the text)",
}

VOICES = {
    "formal": "formal and professional: precise, calm, no slang, no emoji",
    "casual": "casual and friendly: simple everyday words, speaks to the reader directly, at most one emoji",
    "playful": "playful and energetic: a light joke or wordplay, lively rhythm, at most two emoji",
}

LANGUAGE_NAMES = {"pl": "Polish", "en": "English"}

DESCRIBE_IMAGE = """This photo shows one product for an online shop. Describe it for a copywriter as JSON:
- name: a short generic product name (e.g. "ceramic mug"),
- category: one word or two,
- colours: the main colours,
- features: 3-5 visible features (shape, material, parts, details),
- use: who would use it and for what, in one sentence.
Describe only what you can see. Answer in {language}."""

IMAGE_SCHEMA = {
    "type": "object",
    "properties": {
        "name": {"type": "string"},
        "category": {"type": "string"},
        "colours": {"type": "array", "items": {"type": "string"}},
        "features": {"type": "array", "items": {"type": "string"}},
        "use": {"type": "string"},
    },
    "required": ["name", "category", "colours", "features", "use"],
}


def system_prompt(forbidden: list[str]) -> str:
    return SYSTEM.format(forbidden=", ".join(f'"{word}"' for word in forbidden))


def format_rule(kind: str, limits: dict) -> str:
    return FORMATS[kind].format(**limits.get(kind, {}))


def product_facts(product: Product) -> str:
    facts = {
        "name": product.name,
        "category": product.category,
        "features": product.features,
        "audience": product.audience,
    }
    return json.dumps({key: value for key, value in facts.items() if value}, ensure_ascii=False)


def user_message(product: Product, kind: str, voice: str, lang: str, limits: dict) -> str:
    keyword = f'\nUse the keyword "{product.keyword}" naturally in the text.' if product.keyword else ""
    return (
        f"Product: {product_facts(product)}\n"
        f"Write {format_rule(kind, limits)}.\n"
        f"Brand voice: {VOICES[voice]}.\n"
        f"Language: {LANGUAGE_NAMES[lang]}.{keyword}"
    )


def messages(product: Product, kind: str, voice: str, lang: str, limits: dict, forbidden: list[str]) -> list[dict]:
    return [
        {"role": "system", "content": system_prompt(forbidden)},
        {"role": "user", "content": user_message(product, kind, voice, lang, limits)},
    ]
