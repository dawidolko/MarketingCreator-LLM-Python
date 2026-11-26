"""
Catalogue view: a CSV of products, the formats and the voice; tiles, the chart, the files and the table stay hidden
until the run ends, so the empty page has no blank boxes.
"""

from pathlib import Path

import gradio as gr

from marketer.batch import run_batch
from marketer.config import ROOT
from marketer.products import read_products
from marketer.report import save_outputs
from marketer.schema import FORMATS, VOICES, Product
from marketer.service import Creator
from marketer.web.components import private_folder, stats_tiles, view
from marketer.web.i18n import Translator, both_plain, hint, text

COLUMNS = ["product", "format", "passed", "failed_checks", "text", "hashtags"]


def build(creator: Creator, t: Translator, products: list[Product]) -> None:
    def run(path: str | None, kinds: list[str], voice: str, limit: int, progress=gr.Progress()):
        if not path:
            raise gr.Error(both_plain("error.file"))
        if not kinds:
            raise gr.Error(both_plain("error.formats"))
        source = Path(path)
        chosen = read_products(source)
        chosen = chosen[: int(limit)] if limit else chosen
        table, _ = run_batch(creator.llm, chosen, kinds, voice, progress.tqdm)
        paths = save_outputs(
            table, private_folder(creator.settings.output_dir), source.name, creator.settings.text_model
        )
        return (
            stats_tiles(table),
            gr.update(value=str(paths["chart"]), visible=True),
            gr.update(value=table[COLUMNS], visible=True),
            gr.update(value=[str(value) for value in paths.values()], visible=True),
        )

    with view("batch"):
        with gr.Row(equal_height=False):
            with gr.Column(scale=4, min_width=320, elem_classes=["sheet"]):
                upload = t.bind(
                    gr.File(
                        label=text("en", "batch.file"),
                        file_types=[".csv"],
                        value=str(ROOT / "data" / "products.csv"),
                    ),
                    "batch.file",
                )
                kinds = t.bind(
                    gr.CheckboxGroup(list(FORMATS), value=list(FORMATS), label=text("en", "formats")), "formats"
                )
                voice = t.bind(gr.Radio(list(VOICES), value="casual", label=text("en", "voice")), "voice")
                limit = t.bind(gr.Slider(0, 20, value=3, step=1, label=text("en", "batch.limit")), "batch.limit")
                button = t.bind(
                    gr.Button(text("en", "batch.button"), variant="primary", size="lg"), "batch.button", "value"
                )
                files = t.bind(
                    gr.File(label=text("en", "batch.files"), file_count="multiple", visible=False), "batch.files"
                )
            with gr.Column(scale=7, min_width=380):
                tiles = gr.HTML(hint("batch.hint"))
                chart = gr.Image(type="filepath", show_label=False, visible=False, elem_classes=["surface"])
        table = t.bind(
            gr.Dataframe(
                label=text("en", "batch.table"),
                wrap=True,
                max_height=520,
                column_widths=["16%", "9%", "7%", "10%", "42%", "16%"],
                elem_id="batch-table",
                elem_classes=["surface"],
                visible=False,
            ),
            "batch.table",
        )
        button.click(run, [upload, kinds, voice, limit], [tiles, chart, table, files])
