"""
Photo tab: a product photo (or one of the generated samples), the format, voice and language; the card of what the
vision model saw comes first, then the copy written from it.
"""

from pathlib import Path

import gradio as gr

from marketer.config import ROOT
from marketer.schema import FORMATS, LANGUAGES, VOICES, Product
from marketer.service import Creator
from marketer.web.components import copy_card, seen_card
from marketer.web.i18n import Translator, both_plain, hint, text


def build(creator: Creator, t: Translator, products: list[Product]) -> None:
    def run(path: str | None, kind: str, voice: str, lang: str) -> str:
        if not path:
            raise gr.Error(both_plain("error.photo"))
        seen, result = creator.from_image(Path(path), kind, voice, lang)
        return seen_card(seen) + copy_card(result)

    images = sorted(str(path) for path in (ROOT / "data" / "images").glob("*.png"))

    with t.bind(gr.Tab(text("en", "tab.photo")), "tab.photo"):
        with gr.Row(equal_height=False):
            with gr.Column(scale=1, min_width=340):
                image = t.bind(gr.Image(type="filepath", label=text("en", "photo"), height=300), "photo")
                kind = t.bind(gr.Radio(list(FORMATS), value="description", label=text("en", "format")), "format")
                voice = t.bind(gr.Radio(list(VOICES), value="casual", label=text("en", "voice")), "voice")
                lang = t.bind(gr.Radio(list(LANGUAGES), value="pl", label=text("en", "language")), "language")
                button = t.bind(
                    gr.Button(text("en", "photo.button"), variant="primary", size="lg"), "photo.button", "value"
                )
                if images:
                    gr.Examples(images, inputs=image, label="Examples · Przykłady", examples_per_page=6)
            with gr.Column(scale=1, min_width=380):
                result = gr.HTML(hint("photo.hint"))
        button.click(run, [image, kind, voice, lang], result)
