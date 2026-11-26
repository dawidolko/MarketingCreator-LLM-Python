"""
Creator: the one entry point used by the CLI, the web app and the scripts, so every interface writes copy the same
way for the same product.
"""

from pathlib import Path

from marketer.config import Settings, settings
from marketer.generate import generate
from marketer.llm import LLM
from marketer.schema import Generation, Product
from marketer.vision import Seen, from_image


class Creator:
    def __init__(self, config: Settings | None = None):
        self.settings = config or settings()
        self.llm = LLM(self.settings)

    def write(
        self, product: Product, kind: str, voice: str = "casual", lang: str | None = None, options: dict | None = None
    ) -> Generation:
        return generate(self.llm, product, kind, voice, lang, options)

    def from_image(
        self, image: Path | bytes, kind: str, voice: str = "casual", lang: str = "pl", keyword: str = ""
    ) -> tuple[Seen, Generation]:
        return from_image(self.llm, image, kind, voice, lang, keyword)
