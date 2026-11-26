"""
The Gradio web app. A sticky top bar holds the wordmark, one pill per view and the PL / EN and light / dark toggles;
under it a short headline line names the open view and shows the models in use and whether Ollama answers. Every view
lives in its own module in web/tabs as a column, and the pills switch the visible column in the browser only, so
nothing is sent to the server and the page does not jump. The open view, the language and the theme are kept in the
browser's localStorage, and the page still works when storage is blocked. The copy buttons of the cards share one
click listener that writes the card's text to the clipboard.
"""

from functools import partial
from pathlib import Path

import gradio as gr

from marketer.products import read_products
from marketer.service import Creator
from marketer.web.components import VIEWS, lead, wordmark
from marketer.web.i18n import Translator, text
from marketer.web.tabs import batch, campaign, params, photo, write

STYLE = Path(__file__).with_name("style.css")

SET_LANGUAGE = """(lang) => {
  document.body.classList.toggle('lang-pl', lang === 'pl');
  document.querySelectorAll('#toggles .lang').forEach((b) => b.classList.toggle('active', b.id === 'lang-' + lang));
  try { localStorage.setItem('mc-lang', lang); } catch (e) {}
  return lang;
}"""

SET_VIEW = """(name) => {
  document.body.dataset.view = name;
  document.querySelectorAll('#nav .pill').forEach((b) => b.classList.toggle('active', b.id === 'pill-' + name));
  try { localStorage.setItem('mc-view', name); } catch (e) {}
}"""

TOGGLE_THEME = """() => {
  const dark = document.body.classList.toggle('dark');
  try { localStorage.setItem('mc-theme', dark ? 'dark' : 'light'); } catch (e) {}
}"""

COPY_LISTENER = """() => {
  if (window.mcCopy) return;
  window.mcCopy = true;
  document.addEventListener('click', (event) => {
    const button = event.target.closest('.copy-btn');
    if (!button) return;
    const done = () => {
      button.classList.add('done');
      setTimeout(() => button.classList.remove('done'), 1600);
    };
    const fallback = () => {
      const area = document.createElement('textarea');
      area.value = button.dataset.copy;
      document.body.appendChild(area);
      area.select();
      try { document.execCommand('copy'); done(); } catch (e) {}
      area.remove();
    };
    if (navigator.clipboard && window.isSecureContext) {
      navigator.clipboard.writeText(button.dataset.copy).then(done, fallback);
    } else {
      fallback();
    }
  });
}"""

RESTORE = (
    "() => {\n"
    "  let lang = 'en', theme = null, view = 'write';\n"
    "  try {\n"
    "    lang = localStorage.getItem('mc-lang') || 'en';\n"
    "    theme = localStorage.getItem('mc-theme');\n"
    "    view = localStorage.getItem('mc-view') || 'write';\n"
    "  } catch (e) {}\n"
    "  if (theme) document.body.classList.toggle('dark', theme === 'dark');\n"
    f"  if (!{list(VIEWS)}.includes(view)) view = 'write';\n"
    f"  ({SET_VIEW})(view);\n"
    f"  ({COPY_LISTENER})();\n"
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
        with gr.Row(elem_id="topbar", equal_height=True):
            gr.HTML(wordmark(), elem_id="wordmark")
            with gr.Row(elem_id="nav"):
                pills = {
                    name: t.bind(
                        gr.Button(
                            text("en", f"nav.{name}"),
                            size="sm",
                            elem_id=f"pill-{name}",
                            elem_classes=["pill", "active"] if name == "write" else ["pill"],
                        ),
                        f"nav.{name}",
                        "value",
                    )
                    for name in VIEWS
                }
            with gr.Row(elem_id="toggles"):
                polish = gr.Button("PL", size="sm", elem_id="lang-pl", elem_classes=["lang"])
                english = gr.Button("EN", size="sm", elem_id="lang-en", elem_classes=["lang", "active"])
                theme = t.bind(gr.Button(text("en", "theme"), size="sm", elem_id="theme"), "theme", "value")
        gr.HTML(lead(models, ollama_status(creator), len(products)), elem_id="lead")
        for module in (write, photo, batch, campaign, params):
            module.build(creator, t, products)
        for name, pill in pills.items():
            pill.click(None, js=f"() => {{ ({SET_VIEW})('{name}'); }}")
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
    theme = gr.themes.Base(
        primary_hue=gr.themes.colors.rose,
        secondary_hue=gr.themes.colors.violet,
        neutral_hue=gr.themes.colors.stone,
        font=[gr.themes.GoogleFont("DM Sans"), "system-ui", "sans-serif"],
        font_mono=[gr.themes.GoogleFont("JetBrains Mono"), "ui-monospace", "monospace"],
        radius_size=gr.themes.sizes.radius_lg,
    ).set(
        body_background_fill="#fbf8f4",
        body_background_fill_dark="#1d1d1f",
        body_text_color="#1d1d1f",
        body_text_color_dark="#f1ede7",
        body_text_color_subdued="#6f6a64",
        body_text_color_subdued_dark="#a8a29b",
        background_fill_primary="#ffffff",
        background_fill_primary_dark="#26262a",
        background_fill_secondary="#f5f0e9",
        background_fill_secondary_dark="#2d2d32",
        border_color_primary="#ece4da",
        border_color_primary_dark="#3a3a40",
        block_background_fill="#ffffff",
        block_background_fill_dark="#26262a",
        block_border_width="0px",
        block_shadow="none",
        block_label_background_fill="transparent",
        block_label_background_fill_dark="transparent",
        block_label_border_width="0px",
        block_label_text_color="#1d1d1f",
        block_label_text_color_dark="#f1ede7",
        block_label_text_weight="600",
        block_title_text_weight="600",
        input_background_fill="#fbf8f4",
        input_background_fill_dark="#1d1d1f",
        input_border_width="1px",
        input_border_color="#e6ddd2",
        input_border_color_dark="#45454c",
        input_border_color_focus="#7c5cff",
        input_border_color_focus_dark="#a08bff",
        input_shadow="none",
        input_radius="12px",
        checkbox_label_background_fill="#fbf8f4",
        checkbox_label_background_fill_dark="#1d1d1f",
        checkbox_label_background_fill_selected="#efeaff",
        checkbox_label_background_fill_selected_dark="#352d55",
        checkbox_label_border_width="1px",
        checkbox_label_border_color="#e6ddd2",
        checkbox_label_border_color_dark="#45454c",
        checkbox_label_border_color_selected="#7c5cff",
        checkbox_label_border_color_selected_dark="#a08bff",
        checkbox_label_text_color_selected="#3d2a9e",
        checkbox_label_text_color_selected_dark="#e6e0ff",
        checkbox_background_color_selected="#7c5cff",
        checkbox_border_color_selected="#7c5cff",
        button_primary_background_fill="#ff5a5f",
        button_primary_background_fill_hover="#f2464c",
        button_primary_background_fill_dark="#ff5a5f",
        button_primary_background_fill_hover_dark="#ff7377",
        button_primary_text_color="#ffffff",
        button_primary_text_color_dark="#ffffff",
        button_primary_border_color="#ff5a5f",
        button_primary_border_color_dark="#ff5a5f",
        button_primary_shadow="0 12px 24px -12px rgba(255, 90, 95, 0.9)",
        button_large_radius="14px",
        button_small_radius="999px",
        button_secondary_background_fill="#ffffff",
        button_secondary_background_fill_dark="#2d2d32",
        button_secondary_border_color="#e6ddd2",
        button_secondary_border_color_dark="#45454c",
        slider_color="#ff5a5f",
        slider_color_dark="#ff5a5f",
        loader_color="#ff5a5f",
        color_accent="#ff5a5f",
        color_accent_soft="#ffe4e5",
        color_accent_soft_dark="#4a2a2c",
    )
    return {"theme": theme, "css": STYLE.read_text(encoding="utf-8"), "footer_links": []}
