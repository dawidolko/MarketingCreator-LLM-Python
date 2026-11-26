"""
Campaign view: one product and one format, six variants across the three voices and two temperatures, the passing
ones first.
"""

import gradio as gr

from marketer.campaign import run_campaign
from marketer.schema import FORMATS, Product
from marketer.service import Creator
from marketer.web.components import cards, view
from marketer.web.i18n import Translator, hint, text


def build(creator: Creator, t: Translator, products: list[Product]) -> None:
    by_label = {f"{product.id}. {product.name}": product for product in products}

    def run(label: str, kind: str, progress=gr.Progress()) -> str:
        _, results = run_campaign(creator.llm, by_label[label], kind, progress=progress.tqdm)
        ranked = sorted(results, key=lambda result: not result.passed)
        return cards(ranked)

    with view("campaign"):
        with gr.Row(equal_height=False):
            with gr.Column(scale=4, min_width=320, elem_classes=["sheet"]):
                product = t.bind(
                    gr.Dropdown(list(by_label), value=list(by_label)[3], label=text("en", "sample")), "sample"
                )
                kind = t.bind(gr.Radio(list(FORMATS), value="slogan", label=text("en", "format")), "format")
                button = t.bind(
                    gr.Button(text("en", "campaign.button"), variant="primary", size="lg"), "campaign.button", "value"
                )
            with gr.Column(scale=7, min_width=380):
                result = gr.HTML(hint("campaign.hint"))
        button.click(run, [product, kind], result)
