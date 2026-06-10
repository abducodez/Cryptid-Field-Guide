"""Compose the final collectible field-guide card with Pillow.

This is the shareable artifact (the thing judges screenshot), so it must look
good even if the live UI hiccups. Layout: parchment bg, illustration framed at
top, typeset lore below, rarity stamp in the corner.
"""

import io
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from . import config

CARD_W, CARD_H = 900, 1300
MARGIN = 60
INK = (60, 45, 30)
PARCHMENT = (228, 214, 182)

RARITY_COLOR = {
    "Common": (120, 120, 120),
    "Uncommon": (70, 130, 90),
    "Rare": (70, 100, 170),
    "Legendary": (170, 120, 40),
}


def _font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    """Load a bundled serif if present, else PIL's default."""
    candidates = []
    fonts_dir = config.ASSETS / "fonts"
    if fonts_dir.exists():
        candidates = sorted(fonts_dir.glob("*.ttf")) + sorted(fonts_dir.glob("*.otf"))
    for path in candidates:
        try:
            return ImageFont.truetype(str(path), size)
        except OSError:
            continue
    return ImageFont.load_default(size)


def _background() -> Image.Image:
    bg_path = config.ASSETS / "parchment.png"
    if bg_path.exists():
        return Image.open(bg_path).convert("RGB").resize((CARD_W, CARD_H))
    return Image.new("RGB", (CARD_W, CARD_H), PARCHMENT)


def compose(creature: dict, illustration: Image.Image) -> Image.Image:
    card = _background()
    draw = ImageDraw.Draw(card)

    # Illustration framed near the top.
    art_size = CARD_W - 2 * MARGIN
    art = illustration.resize((art_size, art_size))
    card.paste(art, (MARGIN, MARGIN))
    draw.rectangle(
        (MARGIN, MARGIN, MARGIN + art_size, MARGIN + art_size), outline=INK, width=3
    )

    y = MARGIN + art_size + 30
    draw.text((MARGIN, y), creature.get("name", ""), font=_font(54, bold=True), fill=INK)
    y += 64
    draw.text(
        (MARGIN, y),
        creature.get("species", ""),
        font=_font(30),
        fill=INK,
    )
    y += 56

    fields = [
        ("Rarity", creature.get("rarity", "")),
        ("Temperament", creature.get("temperament", "")),
        ("Diet", creature.get("diet", "")),
        ("Habitat", creature.get("habitat", "")),
        ("How to befriend", creature.get("befriending_ritual", "")),
        ("Field notes", creature.get("field_notes", "")),
    ]
    label_font = _font(26, bold=True)
    body_font = _font(24)
    for label, value in fields:
        draw.text((MARGIN, y), f"{label}:", font=label_font, fill=INK)
        y += 32
        for line in textwrap.wrap(str(value), width=58) or [""]:
            draw.text((MARGIN + 20, y), line, font=body_font, fill=INK)
            y += 30
        y += 10

    _rarity_stamp(card, creature.get("rarity", "Common"))
    return card


def _rarity_stamp(card: Image.Image, rarity: str) -> None:
    draw = ImageDraw.Draw(card)
    color = RARITY_COLOR.get(rarity, INK)
    cx, cy, r = CARD_W - MARGIN - 50, MARGIN + 50, 50
    draw.ellipse((cx - r, cy - r, cx + r, cy + r), outline=color, width=4)
    draw.text((cx - r + 10, cy - 8), rarity[:3].upper(), font=_font(22, bold=True), fill=color)


def to_png_bytes(card: Image.Image) -> bytes:
    buf = io.BytesIO()
    card.save(buf, "PNG")
    return buf.getvalue()
