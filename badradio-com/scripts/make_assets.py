#!/usr/bin/env python3
"""Build web images and Open Graph cards from scraped originals."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
ORIGINALS = ROOT / "assets" / "originals"
PUBLIC = ROOT / "public"
SYNE = Path("/tmp/Syne.ttf")
INTER = Path("/usr/share/fonts/truetype/macos/Inter-Medium.ttf")


def syne(size, weight=800):
    font = ImageFont.truetype(str(SYNE), size)
    font.set_variation_by_axes([weight])
    return font


def cover(src, size):
    image = src.convert("RGB")
    target_w, target_h = size
    scale = max(target_w / image.width, target_h / image.height)
    resized = image.resize(
        (round(image.width * scale), round(image.height * scale)),
        Image.Resampling.LANCZOS,
    )
    left = (resized.width - target_w) // 2
    top = (resized.height - target_h) // 2
    return resized.crop((left, top, left + target_w, top + target_h))


def grain():
    # Small tile. Seeded so rebuilds stay stable.
    import random

    rng = random.Random(24)
    tile = Image.new("L", (140, 140))
    px = tile.load()
    for y in range(140):
        for x in range(140):
            px[x, y] = rng.randint(0, 255)
    dest = PUBLIC / "assets" / "grain.png"
    dest.parent.mkdir(parents=True, exist_ok=True)
    tile.save(dest, optimize=True)


def hero():
    src = Image.open(ORIGINALS / "coffee-shop-still.jpg")
    frame = cover(src, (1600, 1000))
    frame = ImageEnhance.Color(frame).enhance(0.86)
    frame = ImageEnhance.Contrast(frame).enhance(1.06)
    dest = PUBLIC / "assets" / "coffee-shop.jpg"
    frame.save(dest, quality=78, optimize=True, progressive=True)
    badge = Image.open(ORIGINALS / "badradio_logo_02.png")
    badge.save(PUBLIC / "assets" / "logo-badge.png", optimize=True)


def og_card(name, kicker, title, deck, photo=False):
    width, height = 1200, 630
    if photo:
        base = cover(Image.open(ORIGINALS / "coffee-shop-still.jpg"), (width, height))
        base = ImageEnhance.Color(base).enhance(0.7)
        base = ImageEnhance.Brightness(base).enhance(0.45)
        base = base.filter(ImageFilter.GaussianBlur(radius=0.6))
    else:
        base = Image.new("RGB", (width, height), "#110e0b")

    overlay = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    shade = ImageDraw.Draw(overlay)
    for i in range(height):
        alpha = int(170 * (i / height))
        shade.line([(0, i), (width, i)], fill=(17, 14, 11, alpha if photo else 0))
    image = Image.alpha_composite(base.convert("RGBA"), overlay)
    draw = ImageDraw.Draw(image)
    draw.rectangle([0, 0, width, 8], fill="#e6a23c")
    draw.text((72, 78), kicker, font=syne(28, 700), fill="#e6a23c")
    draw.text((68, 150), title, font=syne(108, 800), fill="#f6f1e7")
    draw.text((72, 430), deck, font=ImageFont.truetype(str(INTER), 32), fill="#f3c77a")
    draw.text((72, 540), "badradio.com", font=syne(28, 700), fill="#b7ab9b")
    stamp_logo(image)
    dest = PUBLIC / "og" / name
    dest.parent.mkdir(parents=True, exist_ok=True)
    image.convert("RGB").save(dest, quality=82, optimize=True)


def brand_marks():
    """Serve the Live365 profile mark. Do not redraw it."""
    logo = Image.open(ORIGINALS / "ship-jupiter-live365-logo-1350.png").convert("RGB")
    web = logo.copy()
    web.thumbnail((320, 320), Image.Resampling.LANCZOS)
    web.save(PUBLIC / "assets" / "live365-logo.png", optimize=True)
    logo.resize((180, 180), Image.Resampling.LANCZOS).save(
        PUBLIC / "apple-touch-icon.png", optimize=True
    )
    logo.resize((64, 64), Image.Resampling.LANCZOS).save(
        PUBLIC / "favicon.png", optimize=True
    )


def stamp_logo(image):
    logo = Image.open(PUBLIC / "assets" / "live365-logo.png").convert("RGBA")
    logo.thumbnail((112, 112), Image.Resampling.LANCZOS)
    image.paste(logo, (image.width - logo.width - 36, 28))


def main():
    grain()
    hero()
    brand_marks()
    og_card(
        "home.jpg",
        "UNDERGROUND FREEFORM",
        "badradio",
        "Deep cuts. Full concerts. No corporate playlist.",
        photo=True,
    )
    og_card(
        "live-at-five.jpg",
        "DAILY  5–7PM  CHICAGO",
        "live at five",
        "Live Concerts only. Two hours. No chatter.",
    )
    og_card(
        "support.jpg",
        "LISTENER  $5   ·   DESK  $10   ·   OUTPOST  $25",
        "support",
        "The stream stays free. Patreon keeps the outpost up.",
    )
    print("assets ready")


if __name__ == "__main__":
    main()
