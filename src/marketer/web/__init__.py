"""
The Gradio web app. Each tab lives in its own module in web/tabs and gets the shared Creator; the header shows the
models in use and whether Ollama answers, so a missing model is visible before the first click. The toolbar switches
the interface language (PL / EN) and the light or dark theme; both choices are kept in the browser's localStorage,
and the page still works when storage is blocked.
"""

from functools import partial
from pathlib import Path

import gradio as gr

from marketer.products import read_products
from marketer.service import Creator
from marketer.web.components import header
from marketer.web.i18n import Translator, text
from marketer.web.tabs import batch, campaign, params, photo, write

STYLE = Path(__file__).with_name("style.css")

SET_LANGUAGE = """(lang) => {
  document.body.classList.toggle('lang-pl', lang === 'pl');
  document.querySelectorAll('#toolbar .lang').forEach((b) => b.classList.toggle('active', b.id === 'lang-' + lang));
  try { localStorage.setItem('mc-lang', lang); } catch (e) {}
  return lang;
}"""

TOGGLE_THEME = """() => {
  const dark = document.body.classList.toggle('dark');
  try { localStorage.setItem('mc-theme', dark ? 'dark' : 'light'); } catch (e) {}
}"""

RESTORE = (
    "() => {\n"
    "  let lang = 'en', theme = null;\n"
    "  try { lang = localStorage.getItem('mc-lang') || 'en'; theme = localStorage.getItem('mc-theme'); } catch (e) {}\n"
    "  if (theme) document.body.classList.toggle('dark', theme === 'dark');\n"
    f"  return ({SET_LANGUAGE})(lang);\n"
    "}"
)


def ollama_status(creator: Creator) -> list[str] | None:
    try:
        return creator.llm.missing_models()
    except Exception:
        return None


def build(creator: Creator | None = None) -> gr.Blocks:
    creator = creator or Creator()
    settings = creator.settings
    models = [("text", settings.text_model), ("vision", settings.vision_model)]
    products = read_products(settings.path("products"))
    t = Translator()
    with gr.Blocks(title="Marketing Creator") as app:
        language = gr.Textbox(value="en", visible=False)
        with gr.Row(elem_id="toolbar"):
            polish = gr.Button("PL", size="sm", elem_id="lang-pl", elem_classes=["lang"])
            english = gr.Button("EN", size="sm", elem_id="lang-en", elem_classes=["lang", "active"])
            theme = t.bind(gr.Button(text("en", "theme"), size="sm", elem_id="theme"), "theme", "value")
        gr.HTML(header(models, ollama_status(creator), len(products)))
        with gr.Tabs():
            for tab in (write, photo, batch, campaign, params):
                tab.build(creator, t, products)
        for button, lang in ((polish, "pl"), (english, "en")):
            button.click(
                partial(t.updates, lang),
                None,
                t.components,
                js=f"() => {{ ({SET_LANGUAGE})('{lang}'); }}",
                show_progress="hidden",
            )
        theme.click(None, js=TOGGLE_THEME)
        app.load(t.restore, language, t.components, js=RESTORE, show_progress="hidden")
    return app


def launch_options() -> dict:
    theme = gr.themes.Soft(
        primary_hue="orange",
        secondary_hue="amber",
        neutral_hue="slate",
        font=[gr.themes.GoogleFont("Inter"), "system-ui", "sans-serif"],
        radius_size="lg",
    ).set(
        body_background_fill="#f4f1ec",
        background_fill_primary="#f4f1ec",
        block_background_fill="#ffffff",
        block_border_width="1px",
        block_border_color="#e3ddd3",
        block_shadow="0 1px 2px rgba(15, 23, 42, 0.05), 0 8px 20px -12px rgba(15, 23, 42, 0.18)",
        block_label_background_fill="#ffedd5",
        panel_background_fill="#ffffff",
        input_background_fill="#fbfaf8",
        input_border_width="1px",
        input_border_color="#d6cfc4",
        input_shadow="none",
        checkbox_label_background_fill="#fbfaf8",
        checkbox_label_border_width="1px",
        checkbox_label_border_color="#d6cfc4",
        checkbox_label_text_color="#1e293b",
        button_secondary_background_fill="#ffffff",
        button_secondary_border_color="#d6cfc4",
        button_primary_shadow="0 6px 16px -8px rgba(234, 88, 12, 0.7)",
        body_background_fill_dark="#14110f",
        background_fill_primary_dark="#14110f",
        block_border_color_dark="#3a312a",
        block_shadow_dark="0 8px 20px -14px rgba(0, 0, 0, 0.8)",
        input_border_color_dark="#4a3f36",
        checkbox_label_border_color_dark="#4a3f36",
    )
    return {"theme": theme, "css": STYLE.read_text(encoding="utf-8"), "footer_links": []}
