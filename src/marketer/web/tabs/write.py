"""
Write view: a numbered brief on the left (1 the product, typed in or filled from a sample; 2 the brand voice and the
language; 3 the formats) and a grid of copy cards on the right, one colour per format. The cards appear one by one as
each format is written, so four formats do not leave the page empty for half a minute.
"""

import gradio as gr

from marketer.schema import FORMATS, LANGUAGES, VOICES, Product
from marketer.service import Creator
from marketer.web.components import cards, step, view
from marketer.web.i18n import Translator, both_plain, hint, text


def build(creator: Creator, t: Translator, products: list[Product]) -> None:
    by_label = {f"{product.id}. {product.name}": product for product in products}

    def fill(label: str):
        product = by_label[label]
        return product.name, "\n".join(product.features), product.audience, product.keyword, product.lang

    def run(name: str, features: str, audience: str, keyword: str, kinds: list[str], voice: str, lang: str):
        if not name.strip():
            raise gr.Error(both_plain("error.name"))
        if not kinds:
            raise gr.Error(both_plain("error.formats"))
        product = Product(
            name=name, features=features.replace("\n", ";"), audience=audience, keyword=keyword, lang=lang
        )
        done = []
        for kind in kinds:
            done.append(creator.write(product, kind, voice, lang))
            yield cards(done)

    with view("write"), gr.Row(equal_height=False):
        with gr.Column(scale=4, min_width=320, elem_classes=["sheet", "brief"]):
            gr.HTML(step(1, "step.product"))
            sample = t.bind(gr.Dropdown(list(by_label), value=None, label=text("en", "sample")), "sample")
            name = t.bind(gr.Textbox(label=text("en", "name")), "name")
            features = t.bind(gr.Textbox(label=text("en", "features"), lines=4), "features")
            with gr.Row():
                audience = t.bind(gr.Textbox(label=text("en", "audience")), "audience")
                keyword = t.bind(gr.Textbox(label=text("en", "keyword")), "keyword")
            gr.HTML(step(2, "step.voice"))
            voice = t.bind(gr.Radio(list(VOICES), value="casual", label=text("en", "voice"), show_label=False), "voice")
            lang = t.bind(gr.Radio(list(LANGUAGES), value="pl", label=text("en", "language")), "language")
            gr.HTML(step(3, "step.formats"))
            kinds = t.bind(
                gr.CheckboxGroup(list(FORMATS), value=list(FORMATS), label=text("en", "formats"), show_label=False),
                "formats",
            )
            button = t.bind(gr.Button(text("en", "write"), variant="primary", size="lg"), "write", "value")
        with gr.Column(scale=7, min_width=380):
            result = gr.HTML(hint("copy.hint"))
    sample.change(fill, sample, [name, features, audience, keyword, lang], show_progress="hidden")
    button.click(run, [name, features, audience, keyword, kinds, voice, lang], result)
