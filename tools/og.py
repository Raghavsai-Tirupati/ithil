"""Make per-page social preview images in assets/img/og/ (re-run after changing titles below).
Run from the repo root:  uv run --with pillow --with fonttools --with brotli python tools/og.py
build.py picks up assets/img/og/<page>.jpg automatically; pages without one use assets/img/og.jpg."""
import io, pathlib
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "assets/img/og"
W, H = 1200, 630

PAGES = {
    "pilots": ("One month", "to find out."),
    "team": ("The team", "behind Ithil Labs."),
    "faq": ("Questions about", "smaller models."),
    "guide-replace-frontier-model": ("When to replace", "GPT or Claude."),
    "request": ("Start a pilot", "with Ithil Labs."),
    "audit": ("Free AI spend audit", "on your own examples."),
    "ai-spend-calculator": ("AI spend calculator", "API vs a small model."),
    "research-fine-tuned-4b-model-vs-frontier-models-tool-calling": ("A fine-tuned 4B model", "on tool calling."),
    "research-what-narrow-fine-tuning-cannot-teach": ("What narrow fine-tuning", "cannot teach a model."),
}


def font(woff2, size):
    f = TTFont(ROOT / "assets/fonts" / woff2)
    f.flavor = None
    buf = io.BytesIO()
    f.save(buf)
    buf.seek(0)
    return ImageFont.truetype(buf, size)


def base():
    bg = Image.open(ROOT / "assets/img/hero-1600.webp").convert("RGB")
    scale = max(W / bg.width, H / bg.height)
    bg = bg.resize((round(bg.width * scale), round(bg.height * scale)), Image.LANCZOS)
    left, top = (bg.width - W) // 2, (bg.height - H) // 2
    bg = bg.crop((left, top, left + W, top + H))
    # darken toward the left so the type reads
    shade = Image.new("L", (W, 1))
    for x in range(W):
        shade.putpixel((x, 0), int(225 - 150 * min(1, x / (W * 0.85))))
    shade = shade.resize((W, H))
    night = Image.new("RGB", (W, H), (5, 13, 17))
    return Image.composite(night, bg, shade)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    serif = font("instrument-serif-400-latin.woff2", 84)
    logo = Image.open(ROOT / "logo-white.png").convert("RGBA")
    logo = logo.resize((236, round(logo.height * 236 / logo.width)), Image.LANCZOS)
    for slug, (l1, l2) in PAGES.items():
        img = base()
        img.paste(logo, (80, 72), logo)
        d = ImageDraw.Draw(img)
        d.text((80, 360), l1, font=serif, fill=(232, 239, 241), anchor="ls")
        d.text((80, 460), l2, font=serif, fill=(156, 196, 203), anchor="ls")
        img.save(OUT / f"{slug}.jpg", quality=84, optimize=True, progressive=True)
        print("wrote", slug)


if __name__ == "__main__":
    main()
