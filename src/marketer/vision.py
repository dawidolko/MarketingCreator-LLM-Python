"""
Copy from a product photo. The vision model describes what it sees (name, category, colours, features, use) as JSON,
the description becomes a Product, and the text model writes the copy from it exactly as for a typed product. Two
models with one job each: the small vision model only looks, the text model only writes.
"""

import json
import time
from pathlib import Path

from pydantic import BaseModel, Field

from marketer.generate import generate
from marketer.llm import LLM
from marketer.prompts import DESCRIBE_IMAGE, IMAGE_SCHEMA, LANGUAGE_NAMES
from marketer.schema import Generation, Product


class Seen(BaseModel):
    name: str
    category: str = ""
    colours: list[str] = Field(default_factory=list)
    features: list[str] = Field(default_factory=list)
    use: str = ""


def describe(llm: LLM, image: Path | bytes, lang: str = "pl") -> Seen:
    answer = llm.look(image, DESCRIBE_IMAGE.format(language=LANGUAGE_NAMES[lang]), format=IMAGE_SCHEMA)
    return Seen.model_validate(json.loads(answer))


def to_product(seen: Seen, lang: str, keyword: str = "") -> Product:
    colours = ", ".join(seen.colours)
    features = [*seen.features, *([colours] if colours else [])]
    return Product(
        name=seen.name,
        category=seen.category,
        features=features,
        audience=seen.use,
        keyword=keyword,
        lang=lang,
    )


def from_image(
    llm: LLM, image: Path | bytes, kind: str, voice: str, lang: str = "pl", keyword: str = ""
) -> tuple[Seen, Generation]:
    started = time.perf_counter()
    seen = describe(llm, image, lang)
    result = generate(llm, to_product(seen, lang, keyword), kind, voice, lang)
    total = time.perf_counter() - started
    return seen, result.model_copy(
        update={"latency_s": total, "model": f"{llm.settings.vision_model} + {result.model}"}
    )
