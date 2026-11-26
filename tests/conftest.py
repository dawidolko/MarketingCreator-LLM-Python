"""
Shared fixtures: the settings, a sample product and a fake LLM that returns prepared answers and records the calls.
"""

import json

import pytest

from marketer.config import ROOT, load_settings
from marketer.schema import Product


class FakeLLM:
    def __init__(self, answers: list[str], settings):
        self.answers = list(answers)
        self.settings = settings
        self.calls: list[dict] = []

    def chat(self, messages, options=None, format=None, model=None):
        self.calls.append({"messages": messages, "options": options, "format": format, "model": model})
        return self.answers.pop(0)

    def look(self, image, prompt, format=None):
        self.calls.append({"image": image, "prompt": prompt, "format": format})
        return self.answers.pop(0)


def answer(text: str, hashtags: list[str] | None = None) -> str:
    return json.dumps({"text": text, **({"hashtags": hashtags} if hashtags is not None else {})}, ensure_ascii=False)


@pytest.fixture
def settings():
    return load_settings(ROOT / "config.yaml")


@pytest.fixture
def product():
    return Product(
        name="Kubek termiczny Polarny", features="stal;8 godzin", audience="kierowcy", keyword="kubek termiczny"
    )


@pytest.fixture
def fake_llm(settings):
    return lambda *answers: FakeLLM(list(answers), settings)
