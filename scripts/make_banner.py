"""
Builds docs/screenshots/banner.png, the collage at the top of the README, from three web screenshots: the Write view,
the Catalogue view and the Polish dark theme. Each one is cropped to its upper part, given rounded corners and a soft
coloured shadow, and laid on the off-white page colour of the app, the middle one raised, so the banner always matches
the current screenshots. Run it after retaking them.
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
SHOTS = ROOT / "docs" / "screenshots"
PAPER = (251, 248, 244)
SHADOWS = [(255, 90, 95), (124, 92, 255), (29, 29, 31)]
WIDTH, HEIGHT = 2400, 900
CARD_WIDTH, CARD_HEIGHT = 760, 700
RADIUS = 28


def card(path: Path) -> Image.Image:
    shot = Image.open(path).convert("RGB")
    crop = shot.crop((0, 0, shot.width, min(shot.height, int(shot.width * CARD_HEIGHT / CARD_WIDTH))))
    crop = crop.resize((CARD_WIDTH, CARD_HEIGHT), Image.LANCZOS)
    mask = Image.new("L", crop.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, *crop.size), RADIUS, fill=255)
    crop.putalpha(mask)
    return crop


def shadow(colour: tuple[int, int, int]) -> Image.Image:
    layer = Image.new("RGBA", (CARD_WIDTH + 160, CARD_HEIGHT + 160), (0, 0, 0, 0))
    ImageDraw.Draw(layer).rounded_rectangle((80, 100, 80 + CARD_WIDTH, 100 + CARD_HEIGHT), RADIUS, fill=(*colour, 90))
    return layer.filter(ImageFilter.GaussianBlur(36))


def main() -> None:
    banner = Image.new("RGBA", (WIDTH, HEIGHT), (*PAPER, 255))
    names = ["01_write.png", "03_catalogue.png", "06_polish_dark.png"]
    gap = (WIDTH - 3 * CARD_WIDTH) // 4
    for index, (name, colour) in enumerate(zip(names, SHADOWS, strict=True)):
        left = gap + index * (CARD_WIDTH + gap)
        top = 60 if index == 1 else 120
        banner.alpha_composite(shadow(colour), (left - 80, top - 80))
        banner.alpha_composite(card(SHOTS / name), (left, top))
    banner.convert("RGB").save(SHOTS / "banner.png", optimize=True)
    print(SHOTS / "banner.png")


if __name__ == "__main__":
    main()
