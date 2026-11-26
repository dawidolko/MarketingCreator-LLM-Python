"""
Write tab: a product typed in or filled from a sample, the formats, the brand voice and the language; the cards appear
one by one as each format is written, so four formats do not leave the page empty for half a minute.
"""

import gradio as gr

from marketer.schema import FORMATS, LANGUAGES, VOICES, Product
from marketer.service import Creator
from marketer.web.components import cards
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

    with t.bind(gr.Tab(text("en", "tab.write")), "tab.write"):
        with gr.Row(equal_height=False):
            with gr.Column(scale=1, min_width=340):
                sample = t.bind(gr.Dropdown(list(by_label), value=None, label=text("en", "sample")), "sample")
                name = t.bind(gr.Textbox(label=text("en", "name")), "name")
                features = t.bind(gr.Textbox(label=text("en", "features"), lines=4), "features")
                with gr.Row():
                    audience = t.bind(gr.Textbox(label=text("en", "audience")), "audience")
                    keyword = t.bind(gr.Textbox(label=text("en", "keyword")), "keyword")
                kinds = t.bind(
                    gr.CheckboxGroup(list(FORMATS), value=list(FORMATS), label=text("en", "formats")), "formats"
                )
                voice = t.bind(gr.Radio(list(VOICES), value="casual", label=text("en", "voice")), "voice")
                lang = t.bind(gr.Radio(list(LANGUAGES), value="pl", label=text("en", "language")), "language")
                button = t.bind(gr.Button(text("en", "write"), variant="primary", size="lg"), "write", "value")
            with gr.Column(scale=1, min_width=380):
                result = gr.HTML(hint("copy.hint"))
        sample.change(fill, sample, [name, features, audience, keyword, lang], show_progress="hidden")
        button.click(run, [name, features, audience, keyword, kinds, voice, lang], result)
