"""
Runs the photo path on all six sample images (one format each, Polish and English alternating) and writes what the
vision model saw, the copy and its checks to examples/images/README.md, so the multimodal example is a real run.
"""

from marketer.config import ROOT
from marketer.service import Creator

OUTPUT = ROOT / "examples" / "images"
JOBS = [
    ("mug.png", "description", "casual", "pl"),
    ("sneaker.png", "post", "playful", "pl"),
    ("headphones.png", "slogan", "playful", "en"),
    ("backpack.png", "description", "formal", "en"),
    ("lamp.png", "headline", "casual", "en"),
    ("bottle.png", "post", "casual", "pl"),
]


def main() -> None:
    creator = Creator()
    lines = [
        "# Copy from product photos",
        "",
        f"Output of `python scripts/image_examples.py`: `{creator.settings.vision_model}` describes each photo, "
        f"`{creator.settings.text_model}` writes the copy from the description.",
        "",
    ]
    for name, kind, voice, lang in JOBS:
        seen, result = creator.from_image(ROOT / "data" / "images" / name, kind, voice, lang)
        checks = ", ".join(f"{'✓' if c.passed else '✗'} {c.name}" for c in result.checks) or result.error
        lines += [
            f"## {name} → {kind}, {voice}, {lang}",
            "",
            f"![{seen.name}](../../data/images/{name})",
            "",
            f"**Seen:** {seen.name} ({seen.category}); colours: {', '.join(seen.colours)}; "
            f"features: {'; '.join(seen.features)}; use: {seen.use}",
            "",
            f"**Copy:** {result.text}" + (f"  \n**Hashtags:** {' '.join(result.hashtags)}" if result.hashtags else ""),
            "",
            f"**Checks:** {checks} · {result.latency_s:.1f} s",
            "",
        ]
        print(name, kind, result.passed)
    OUTPUT.mkdir(parents=True, exist_ok=True)
    (OUTPUT / "README.md").write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    main()
