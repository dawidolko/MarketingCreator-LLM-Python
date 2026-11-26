"""
Settings of the app. config.yaml holds the model options, the length limits of every format and the words copy must
never use; environment variables (or .env) override the Ollama address and the model names, so the same image runs
against Ollama in Docker or on the host.
"""

import os
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

import yaml
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[2]


@dataclass(frozen=True)
class Settings:
    ollama_host: str
    text_model: str
    vision_model: str
    generation: dict = field(default_factory=dict)
    vision: dict = field(default_factory=dict)
    limits: dict = field(default_factory=dict)
    forbidden_words: list = field(default_factory=list)
    paths: dict = field(default_factory=dict)

    def path(self, key: str) -> Path:
        value = Path(self.paths[key])
        return value if value.is_absolute() else ROOT / value

    @property
    def output_dir(self) -> Path:
        directory = self.path("output")
        directory.mkdir(parents=True, exist_ok=True)
        return directory


def load_settings(config_file: Path | None = None) -> Settings:
    load_dotenv(ROOT / ".env")
    raw = yaml.safe_load((config_file or ROOT / "config.yaml").read_text(encoding="utf-8"))
    models = raw["models"]
    return Settings(
        ollama_host=os.getenv("OLLAMA_HOST", "http://localhost:11434"),
        text_model=os.getenv("TEXT_MODEL", models["text"]),
        vision_model=os.getenv("VISION_MODEL", models["vision"]),
        generation=raw.get("generation", {}),
        vision=raw.get("vision", {}),
        limits=raw.get("limits", {}),
        forbidden_words=raw.get("forbidden_words", []),
        paths=raw.get("paths", {}),
    )


@lru_cache
def settings() -> Settings:
    return load_settings()
