"""
Interface language of the web app, English or Polish. Gradio components register with the Translator together with
the property that holds their text, and the PL and EN buttons return one update per component. Text inside HTML
(the header, hints, card labels) carries both languages and CSS shows the one named by the class on <body>, so
switching never clears a result already on the screen. Only the interface changes: product data and the generated
copy stay as they are.
"""

from collections.abc import Callable

import gradio as gr

LANGUAGES = ("en", "pl")

TEXT = {
    "en": {
        "tab.write": "Write copy",
        "tab.photo": "From a photo",
        "tab.batch": "Catalogue",
        "tab.campaign": "Campaign",
        "tab.params": "Parameters",
        "hero.text": "Marketing copy from a local LLM: ad headlines, slogans, product descriptions and social posts, "
        "from typed facts or a product photo, for one product or a whole catalogue.",
        "hero.up": "Ollama connected",
        "hero.down": "Ollama unreachable",
        "hero.missing": "missing",
        "role.text": "text",
        "role.vision": "vision",
        "theme": "Light / dark",
        "sample": "Fill from a sample product",
        "name": "Product name",
        "features": "Features (one per line)",
        "audience": "Who it is for",
        "keyword": "Keyword the copy must contain",
        "formats": "Formats",
        "format": "Format",
        "voice": "Brand voice",
        "language": "Language of the copy",
        "write": "Write copy",
        "copy.hint": "The copy appears here: one card per format with the automatic checks under it.",
        "photo": "Product photo",
        "photo.button": "Describe and write",
        "photo.hint": "The vision model describes the photo, then the text model writes the copy from it.",
        "seen": "Seen in the photo",
        "seen.colours": "colours",
        "seen.features": "features",
        "seen.use": "use",
        "checks": "Checks",
        "batch.file": "Products (.csv with a name column)",
        "batch.limit": "Products to use (0 = all)",
        "batch.button": "Write the catalogue",
        "batch.hint": "The pass rates, the chart and the files appear here after the run.",
        "batch.files": "Results: CSV, catalogue, report, chart",
        "batch.table": "Generated copy",
        "tile.pieces": "pieces",
        "tile.passed": "passed checks",
        "tile.products": "products",
        "tile.seconds": "s per piece",
        "campaign.button": "Write the variants",
        "campaign.hint": "Six variants: three brand voices at two temperatures, passing ones first.",
        "params.parameter": "Parameter",
        "params.low": "First value",
        "params.high": "Second value",
        "params.runs": "Runs per value",
        "params.button": "Compare",
        "params.hint": "The same request is sent several times without a fixed seed for each value; the table shows "
        "how the style changes.",
        "params.distinct": "different outputs",
        "params.words": "words",
        "params.ttr": "different words (TTR)",
        "params.d2": "different word pairs",
        "params.excl": "exclamation marks",
        "error.name": "Write the product name first.",
        "error.photo": "Add a photo first.",
        "error.file": "Add a .csv file first.",
        "error.formats": "Choose at least one format.",
    },
    "pl": {
        "tab.write": "Tworzenie tekstów",
        "tab.photo": "Ze zdjęcia",
        "tab.batch": "Katalog",
        "tab.campaign": "Kampania",
        "tab.params": "Parametry",
        "hero.text": "Teksty marketingowe z lokalnego modelu językowego: hasła reklamowe, slogany, opisy produktów "
        "i posty, z wpisanych cech albo ze zdjęcia produktu, dla jednego produktu albo całego katalogu.",
        "hero.up": "Ollama połączona",
        "hero.down": "Brak połączenia z Ollamą",
        "hero.missing": "brakuje",
        "role.text": "tekst",
        "role.vision": "obraz",
        "theme": "Dzień / noc",
        "sample": "Wypełnij przykładowym produktem",
        "name": "Nazwa produktu",
        "features": "Cechy (jedna w linii)",
        "audience": "Dla kogo",
        "keyword": "Słowo kluczowe, które musi się pojawić",
        "formats": "Formaty",
        "format": "Format",
        "voice": "Styl marki",
        "language": "Język tekstu",
        "write": "Napisz teksty",
        "copy.hint": "Tu pojawią się teksty: osobna karta dla każdego formatu z automatycznymi kontrolami.",
        "photo": "Zdjęcie produktu",
        "photo.button": "Opisz i napisz",
        "photo.hint": "Model wizyjny opisuje zdjęcie, a model tekstowy pisze na tej podstawie tekst.",
        "seen": "Widoczne na zdjęciu",
        "seen.colours": "kolory",
        "seen.features": "cechy",
        "seen.use": "zastosowanie",
        "checks": "Kontrole",
        "batch.file": "Produkty (.csv z kolumną name)",
        "batch.limit": "Liczba produktów (0 = wszystkie)",
        "batch.button": "Napisz katalog",
        "batch.hint": "Po przetworzeniu pojawią się tu odsetki zaliczonych kontroli, wykres i pliki.",
        "batch.files": "Wyniki: CSV, katalog, raport, wykres",
        "batch.table": "Wygenerowane teksty",
        "tile.pieces": "tekstów",
        "tile.passed": "zaliczonych kontroli",
        "tile.products": "produktów",
        "tile.seconds": "s na tekst",
        "campaign.button": "Napisz warianty",
        "campaign.hint": "Sześć wariantów: trzy style marki przy dwóch temperaturach, zaliczone najpierw.",
        "params.parameter": "Parametr",
        "params.low": "Pierwsza wartość",
        "params.high": "Druga wartość",
        "params.runs": "Powtórzeń na wartość",
        "params.button": "Porównaj",
        "params.hint": "To samo zapytanie jest wysyłane kilka razy bez stałego ziarna dla każdej wartości; tabela "
        "pokazuje, jak zmienia się styl.",
        "params.distinct": "różnych wyników",
        "params.words": "słów",
        "params.ttr": "różnych słów (TTR)",
        "params.d2": "różnych par słów",
        "params.excl": "wykrzykników",
        "error.name": "Najpierw wpisz nazwę produktu.",
        "error.photo": "Najpierw dodaj zdjęcie.",
        "error.file": "Najpierw dodaj plik .csv.",
        "error.formats": "Wybierz co najmniej jeden format.",
    },
}


def text(lang: str, key: str, **values) -> str:
    phrase = TEXT.get(lang, TEXT["en"])[key]
    return phrase.format(**values) if values else phrase


def both(key: str, **values) -> str:
    return "".join(f'<span class="t-{lang}">{text(lang, key, **values)}</span>' for lang in LANGUAGES)


def both_plain(key: str) -> str:
    return " / ".join(text(lang, key) for lang in LANGUAGES)


def hint(key: str) -> str:
    return f'<p class="hint">{both(key)}</p>'


class Translator:
    def __init__(self):
        self.bindings: list[tuple[gr.components.Component, Callable[[str], dict]]] = []

    def bind(self, component, key: str, prop: str = "label"):
        self.bindings.append((component, lambda lang: {prop: text(lang, key)}))
        return component

    def bind_with(self, component, render: Callable[[str], dict]):
        self.bindings.append((component, render))
        return component

    @property
    def components(self) -> list:
        return [component for component, _ in self.bindings]

    def updates(self, lang: str) -> list:
        return [gr.update(**render(lang)) for _, render in self.bindings]

    def restore(self, lang: str) -> list:
        if lang not in LANGUAGES or lang == "en":
            return [gr.skip() for _ in self.bindings]
        return self.updates(lang)
