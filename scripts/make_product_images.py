"""
Draws the six sample product photos in data/images with Pillow (a mug, a sneaker, headphones, a backpack, a desk lamp
and a water bottle on a soft studio background), so the multimodal part uses no images made by other people.
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "data" / "images"
SIZE = (640, 640)


def studio(top: str, bottom: str) -> Image.Image:
    image = Image.new("RGB", SIZE, top)
    draw = ImageDraw.Draw(image)
    t, b = Image.new("RGB", (1, 1), top).getpixel((0, 0)), Image.new("RGB", (1, 1), bottom).getpixel((0, 0))
    for y in range(SIZE[1]):
        mix = y / SIZE[1]
        draw.line([(0, y), (SIZE[0], y)], fill=tuple(int(t[i] * (1 - mix) + b[i] * mix) for i in range(3)))
    return image


def shadow(image: Image.Image, box: tuple[int, int, int, int]) -> None:
    layer = Image.new("RGBA", SIZE, (0, 0, 0, 0))
    ImageDraw.Draw(layer).ellipse(box, fill=(0, 0, 0, 90))
    image.paste(layer.filter(ImageFilter.GaussianBlur(14)), (0, 0), layer.filter(ImageFilter.GaussianBlur(14)))


def mug() -> Image.Image:
    image = studio("#f1f3f5", "#d0d7de")
    shadow(image, (170, 470, 470, 520))
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((200, 170, 400, 490), 30, fill="#1c7ed6")
    draw.rounded_rectangle((200, 150, 400, 200), 18, fill="#343a40")
    draw.arc((360, 250, 470, 400), -90, 90, fill="#1864ab", width=22)
    draw.rectangle((215, 300, 385, 330), fill="#a5d8ff")
    return image


def sneaker() -> Image.Image:
    image = studio("#fff4e6", "#ffd8a8")
    shadow(image, (110, 430, 540, 480))
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((110, 400, 540, 450), 22, fill="#f8f9fa", outline="#adb5bd", width=3)
    draw.polygon([(130, 400), (180, 270), (330, 250), (420, 320), (530, 360), (530, 400)], fill="#fa5252")
    for x in range(200, 330, 28):
        draw.line([(x, 285), (x + 25, 330)], fill="#ffffff", width=6)
    draw.polygon([(130, 400), (180, 330), (250, 400)], fill="#c92a2a")
    draw.rectangle((380, 380, 480, 392), fill="#fff3bf")
    return image


def headphones() -> Image.Image:
    image = studio("#f8f0fc", "#e5dbff")
    shadow(image, (150, 480, 490, 520))
    draw = ImageDraw.Draw(image)
    draw.arc((150, 110, 490, 470), 180, 360, fill="#212529", width=34)
    draw.rounded_rectangle((120, 280, 220, 470), 40, fill="#343a40")
    draw.rounded_rectangle((420, 280, 520, 470), 40, fill="#343a40")
    draw.rounded_rectangle((140, 300, 200, 450), 26, fill="#7950f2")
    draw.rounded_rectangle((440, 300, 500, 450), 26, fill="#7950f2")
    return image


def backpack() -> Image.Image:
    image = studio("#ebfbee", "#c3fae8")
    shadow(image, (170, 500, 470, 540))
    draw = ImageDraw.Draw(image)
    draw.arc((240, 90, 400, 220), 180, 360, fill="#2b8a3e", width=18)
    draw.rounded_rectangle((180, 150, 460, 520), 50, fill="#2f9e44")
    draw.rounded_rectangle((220, 330, 420, 480), 30, fill="#2b8a3e", outline="#1b5e20", width=4)
    draw.line([(230, 360), (410, 360)], fill="#ced4da", width=6)
    draw.rounded_rectangle((300, 200, 340, 240), 8, fill="#ffd43b")
    return image


def lamp() -> Image.Image:
    image = studio("#fff9db", "#ffe066")
    shadow(image, (190, 520, 450, 555))
    draw = ImageDraw.Draw(image)
    draw.ellipse((210, 500, 430, 545), fill="#495057")
    draw.line([(320, 520), (260, 330)], fill="#868e96", width=18)
    draw.line([(260, 330), (390, 200)], fill="#868e96", width=18)
    draw.polygon([(360, 150), (470, 210), (420, 290), (330, 230)], fill="#495057")
    draw.ellipse((395, 245, 445, 295), fill="#fff3bf")
    for dx in (0, 30, 60):
        draw.line([(420 + dx // 3, 300 + dx // 2), (440 + dx, 380)], fill="#ffec99", width=5)
    return image


def bottle() -> Image.Image:
    image = studio("#e7f5ff", "#a5d8ff")
    shadow(image, (230, 520, 410, 550))
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((250, 160, 390, 540), 40, fill="#15aabf")
    draw.rounded_rectangle((280, 100, 360, 170), 16, fill="#0b7285")
    draw.arc((330, 60, 400, 130), 200, 20, fill="#0b7285", width=10)
    draw.rounded_rectangle((265, 260, 375, 420), 20, fill="#e3fafc")
    for y in range(290, 400, 30):
        draw.line([(285, y), (355, y)], fill="#99e9f2", width=6)
    return image


PRODUCTS = {
    "mug.png": mug,
    "sneaker.png": sneaker,
    "headphones.png": headphones,
    "backpack.png": backpack,
    "lamp.png": lamp,
    "bottle.png": bottle,
}


def main() -> None:
    OUTPUT.mkdir(parents=True, exist_ok=True)
    for name, draw in PRODUCTS.items():
        draw().save(OUTPUT / name)
    print(f"{len(PRODUCTS)} images in {OUTPUT}")


if __name__ == "__main__":
    main()
