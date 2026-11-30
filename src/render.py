"""Render a branded 1080x1350 quote card for Instagram."""
import os
import textwrap

from PIL import Image, ImageChops, ImageDraw, ImageFont

W, H = 1080, 1350
BG_TOP, BG_BOTTOM = (8, 11, 14), (16, 22, 28)    # near-black, matches website logo
ACCENT = (120, 205, 232)                          # ice blue from the logo
TEXT = (245, 245, 245)
BRAND = os.environ.get("BRAND_NAME", "PROPHECY WEALTH")
HANDLE = os.environ.get("BRAND_HANDLE", "@prophecywealth  ·  ProphecyWealth.com")
LOGO = os.path.join(os.path.dirname(__file__), "..", "brand", "logo-wordmark.png")

FONT_DIR = os.environ.get("FONT_DIR", "/usr/share/fonts/truetype/dejavu")
QUOTE_FONT = os.path.join(FONT_DIR, "DejaVuSerif-Bold.ttf")
SANS_FONT = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")


def _gradient() -> Image.Image:
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)], fill=tuple(int(a + (b - a) * t) for a, b in zip(BG_TOP, BG_BOTTOM)))
    return img


def _fit_quote(d: ImageDraw.ImageDraw, quote: str):
    for size in range(84, 40, -4):
        font = ImageFont.truetype(QUOTE_FONT, size)
        lines = textwrap.wrap(quote, width=max(10, int(1500 / size)))
        line_h = int(size * 1.3)
        widest = max(d.textlength(l, font=font) for l in lines)
        if widest <= W - 180 and line_h * len(lines) <= 700:
            return font, lines, line_h
    return font, lines, line_h


def render(quote: str, out_path: str, label: str = "TRADER MINDSET") -> str:
    img = _gradient()
    d = ImageDraw.Draw(img)

    small = ImageFont.truetype(SANS_FONT, 30)
    d.text((W / 2, 150), label, font=small, fill=ACCENT, anchor="mm")
    d.line([(W / 2 - 60, 195), (W / 2 + 60, 195)], fill=ACCENT, width=4)

    font, lines, line_h = _fit_quote(d, quote)
    y = H / 2 - (line_h * len(lines)) / 2 + line_h / 2
    for line in lines:
        d.text((W / 2, y), line, font=font, fill=TEXT, anchor="mm")
        y += line_h

    d.line([(90, H - 260), (W - 90, H - 260)], fill=(50, 66, 78), width=2)
    if os.path.exists(LOGO):
        logo = Image.open(LOGO).convert("RGB")
        logo = logo.resize((420, int(420 * logo.height / logo.width)), Image.LANCZOS)
        x, y = (W - logo.width) // 2, H - 235
        region = img.crop((x, y, x + logo.width, y + logo.height))
        img.paste(ImageChops.lighter(region, logo), (x, y))  # hides the logo's dark box
    else:
        d.text((W / 2, H - 160), BRAND, font=ImageFont.truetype(SANS_FONT, 34), fill=ACCENT, anchor="mm")
    d.text((W / 2, H - 55), HANDLE, font=ImageFont.truetype(SANS_FONT, 24), fill=(160, 180, 192), anchor="mm")

    img.save(out_path, "JPEG", quality=92)
    return out_path
