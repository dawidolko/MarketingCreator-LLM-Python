"""
Screenshots for the report: runs CLI commands and renders their real output, and the key functions of the code, as
SVG terminal windows with Rich. The SVG files are then converted to PNG for LaTeX.
"""

import inspect
import io
import os
import re
import subprocess
import sys
from importlib import import_module
from pathlib import Path

from rich.console import Console
from rich.syntax import Syntax
from rich.text import Text

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "docs" / "report" / "svg"
WIDTH = 104
CODE_WIDTH = 122
CURSOR = re.compile(r"\x1b\[\d*[AKG]|\r|\x1b\[\?25[lh]")
PROGRESS = re.compile(r"writing \(|variants|^\s*\d\.\d+\s")

COMMANDS = {
    "check": ["check"],
    "write_headphones": ["write", "--id", "4", "--voice", "casual"],
    "write_mug_en": ["write", "--id", "11", "--format", "post", "--voice", "playful"],
    "write_typed": [
        "write",
        "--name",
        "Świeca sojowa Las",
        "--features",
        "wosk sojowy;zapach jodły;40 godzin palenia",
        "--keyword",
        "świeca sojowa",
        "--format",
        "description",
        "--voice",
        "formal",
    ],
    "image_sneaker": ["image", "data/images/sneaker.png", "--format", "post", "--voice", "playful"],
    "image_lamp_en": ["image", "data/images/lamp.png", "--format", "headline", "--lang", "en"],
    "campaign": ["campaign", "--id", "6", "--format", "slogan", "-o", "examples/campaign/running_shoes_slogan.csv"],
    "compare": ["compare", "temperature", "--low", "0.1", "--high", "1.5", "--id", "1", "--format", "slogan"],
    "batch_small": ["batch", "data/products.csv", "--limit", "2", "--formats", "headline,slogan", "-o", "out/shot"],
}

CODE = {
    "code_settings": ("marketer.config", "load_settings"),
    "code_llm": ("marketer.llm", "LLM"),
    "code_schema": ("marketer.schema", "Draft"),
    "code_prompt": ("marketer.prompts", "user_message"),
    "code_generate": ("marketer.generate", "ask"),
    "code_quality": ("marketer.quality", "run_checks"),
    "code_vision": ("marketer.vision", "from_image"),
    "code_batch": ("marketer.batch", "run_batch"),
    "code_campaign": ("marketer.campaign", "run_campaign"),
    "code_metrics": ("marketer.metrics", "style"),
}


def without_progress(output: str) -> str:
    output = CURSOR.sub("", output)
    return "\n".join(line for line in output.splitlines() if not PROGRESS.search(line))


def terminal(name: str, args: list[str]) -> None:
    env = {**os.environ, "COLUMNS": str(WIDTH), "FORCE_COLOR": "1", "TERM": "xterm-256color"}
    command = [str(Path(sys.executable).with_name("marketer")), *args]
    result = subprocess.run(command, cwd=ROOT, env=env, capture_output=True, text=True, check=True)
    console = Console(record=True, width=WIDTH, force_terminal=True, file=io.StringIO())
    console.print(Text("$ marketer " + " ".join(f'"{a}"' if " " in a else a for a in args), style="bold green"))
    console.print(Text.from_ansi(without_progress(result.stdout).rstrip()))
    console.save_svg(str(OUTPUT / f"{name}.svg"), title="terminal")


def code(name: str, module: str, attribute: str) -> None:
    source = inspect.getsource(getattr(import_module(module), attribute))
    console = Console(record=True, width=CODE_WIDTH, file=io.StringIO())
    console.print(Syntax(source, "python", theme="github-dark", line_numbers=False, word_wrap=True))
    console.save_svg(str(OUTPUT / f"{name}.svg"), title=f"src/{module.replace('.', '/')}.py")


def main() -> None:
    OUTPUT.mkdir(parents=True, exist_ok=True)
    wanted = set(sys.argv[1:])
    for name, (module, attribute) in CODE.items():
        if not wanted or name in wanted:
            code(name, module, attribute)
    for name, args in COMMANDS.items():
        if not wanted or name in wanted:
            print(f"running {name}", flush=True)
            terminal(name, args)


if __name__ == "__main__":
    main()
