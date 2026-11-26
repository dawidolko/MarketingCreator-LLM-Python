"""
Parameters view: the same request sent several times without a fixed seed for two values of one parameter, with the
style measures and the outputs side by side, under a table that explains every Ollama parameter.
"""

import gradio as gr

from marketer.metrics import summary
from marketer.schema import FORMATS, Product
from marketer.service import Creator
from marketer.web.components import comparison, view
from marketer.web.i18n import Translator, hint, text

EXPLAINED = """| Parameter | Value here | What it does |
| --- | --- | --- |
| `temperature` | 0.8 | Higher spreads the choice of the next word: bolder copy; lower gives safe wording. |
| `top_p` | 0.9 | Samples only from the most likely words that add up to this share of probability. |
| `top_k` | 40 | Samples only from the k most likely words; 1 always takes the most likely one. |
| `repeat_penalty` | 1.1 | Makes words that already appeared less likely, against repetitive slogans. |
| `num_predict` | 400 | The most tokens one answer may have; too low cuts a post in the middle. |
| `num_ctx` | 4096 | How many tokens the model sees at once: prompt, product facts and answer. |
| `seed` | 42 | Fixes the random choices, so the same request gives the same copy; turned off in this view. |
| `stop` | none | Strings that end the answer early. |
| `format` | JSON schema | Forces an answer with a `text` field (and `hashtags` for a post) that the app can read. |"""

LIMITS = {
    "temperature": (0.0, 2.0, 0.1),
    "top_p": (0.05, 1.0, 0.05),
    "top_k": (1, 200, 1),
    "repeat_penalty": (0.8, 2.0, 0.05),
}


def build(creator: Creator, t: Translator, products: list[Product]) -> None:
    by_label = {f"{product.id}. {product.name}": product for product in products}

    def run(label: str, kind: str, parameter: str, low: float, high: float, runs: int, progress=gr.Progress()):
        rows = []
        for value in (low, high):
            number = int(value) if parameter == "top_k" else round(value, 2)
            options = {parameter: number, "seed": None}
            texts = [
                creator.write(by_label[label], kind, options=options).full_text()
                for _ in progress.tqdm(range(int(runs)), desc=f"{parameter}={number}")
            ]
            rows.append((str(number), summary(texts), texts))
        return comparison(parameter, rows)

    with view("params"):
        with gr.Row(equal_height=False):
            with gr.Column(scale=4, min_width=320, elem_classes=["sheet"]):
                product = t.bind(
                    gr.Dropdown(list(by_label), value=list(by_label)[0], label=text("en", "sample")), "sample"
                )
                kind = t.bind(gr.Radio(list(FORMATS), value="slogan", label=text("en", "format")), "format")
                parameter = t.bind(
                    gr.Radio(list(LIMITS), value="temperature", label=text("en", "params.parameter")),
                    "params.parameter",
                )
                low = t.bind(gr.Number(value=0.2, label=text("en", "params.low")), "params.low")
                high = t.bind(gr.Number(value=1.3, label=text("en", "params.high")), "params.high")
                runs = t.bind(gr.Slider(2, 6, value=4, step=1, label=text("en", "params.runs")), "params.runs")
                button = t.bind(
                    gr.Button(text("en", "params.button"), variant="primary", size="lg"), "params.button", "value"
                )
            with gr.Column(scale=7, min_width=380):
                result = gr.HTML(hint("params.hint"))
        gr.Markdown(EXPLAINED, elem_classes=["surface", "explained"])
        button.click(run, [product, kind, parameter, low, high, runs], result)
