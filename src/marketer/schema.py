"""
The shapes the app works with: a product, a piece of copy as the model must return it, and a generated result with its
quality checks. The Draft model is also turned into the JSON schema passed to Ollama's `format`, so the model always
answers with a text field (and hashtags for a post) instead of free prose around it.
"""

import re
from typing import Literal

from pydantic import BaseModel, Field, field_validator

FORMATS = ("headline", "slogan", "description", "post")
VOICES = ("formal", "casual", "playful")
LANGUAGES = ("pl", "en")

Format = Literal["headline", "slogan", "description", "post"]
Voice = Literal["formal", "casual", "playful"]
Language = Literal["pl", "en"]


class Product(BaseModel):
    id: str = ""
    name: str
    category: str = ""
    features: list[str] = Field(default_factory=list)
    audience: str = ""
    keyword: str = ""
    lang: Language = "pl"

    @field_validator("features", mode="before")
    @classmethod
    def split_features(cls, value):
        if isinstance(value, str):
            return [part.strip() for part in value.split(";") if part.strip()]
        return value or []


class Draft(BaseModel):
    text: str
    hashtags: list[str] = Field(default_factory=list)

    @field_validator("text")
    @classmethod
    def strip_text(cls, value: str) -> str:
        return value.strip().strip('"').strip("„”").strip()

    @field_validator("hashtags")
    @classmethod
    def tidy_hashtags(cls, value: list[str]) -> list[str]:
        tags = []
        for tag in value:
            tag = "#" + re.sub(r"[^\w]", "", tag.strip().lstrip("#"))
            if len(tag) > 1 and tag.lower() not in {t.lower() for t in tags}:
                tags.append(tag)
        return tags


class Check(BaseModel):
    name: str
    passed: bool
    detail: str = ""


class Generation(BaseModel):
    product: str
    format: Format
    voice: Voice
    lang: Language
    text: str
    hashtags: list[str] = Field(default_factory=list)
    model: str
    latency_s: float
    checks: list[Check] = Field(default_factory=list)
    error: str | None = None
    options: dict = Field(default_factory=dict)

    @property
    def passed(self) -> bool:
        return self.error is None and all(check.passed for check in self.checks)

    def failed(self) -> list[str]:
        names = [check.name for check in self.checks if not check.passed]
        return ["answer", *names] if self.error else names

    def full_text(self) -> str:
        return f"{self.text}\n\n{' '.join(self.hashtags)}".strip() if self.hashtags else self.text

    def row(self) -> dict:
        return {
            "product": self.product,
            "format": self.format,
            "voice": self.voice,
            "lang": self.lang,
            "text": self.text,
            "hashtags": " ".join(self.hashtags),
            "passed": self.passed,
            "failed_checks": ";".join(self.failed()),
            "latency_s": round(self.latency_s, 2),
        }


HASHTAG = re.compile(r"#[^\W_]\w*[;,.!?…]*")
SENTENCE_END = re.compile(r"[.!?…]")


def move_hashtags(draft: Draft) -> Draft:
    for start in (match.start() for match in re.finditer("#", draft.text)):
        tail = draft.text[start:]
        if not SENTENCE_END.search(HASHTAG.sub("", tail)):
            found = re.findall(r"#[^\W_]\w*", tail)
            return Draft(text=draft.text[:start].strip(), hashtags=[*draft.hashtags, *found])
    return draft


def draft_schema(with_hashtags: bool) -> dict:
    schema = Draft.model_json_schema()
    if not with_hashtags:
        schema["properties"].pop("hashtags", None)
        schema["required"] = ["text"]
    else:
        schema["required"] = ["text", "hashtags"]
    return schema
