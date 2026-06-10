"""Client for the Modal FLUX endpoint.

Wraps the creature's own illustration_prompt in the LOCKED style prefix (never
the other way round) and derives a deterministic seed from the species name so
the same creature always re-renders identically.

If MODAL_FLUX_URL is unset (local dev) or the call fails, returns a generated
placeholder image so the rest of the pipeline keeps working.
"""

import base64
import hashlib
import io

from PIL import Image, ImageDraw

from . import config


def _seed_for(species: str) -> int:
    digest = hashlib.sha256(species.encode("utf-8")).hexdigest()
    return int(digest[:8], 16)


def _styled_prompt(creature: dict) -> str:
    creature_desc = creature.get("illustration_prompt", "").strip()
    return f"{config.style_prefix()}, {creature_desc}"


def _placeholder(creature: dict) -> Image.Image:
    img = Image.new("RGB", (768, 768), (224, 209, 175))
    draw = ImageDraw.Draw(img)
    draw.ellipse((220, 220, 548, 548), outline=(90, 70, 50), width=4)
    draw.text((40, 40), "[ illustration pending ]", fill=(90, 70, 50))
    draw.text((40, 700), creature.get("name", ""), fill=(90, 70, 50))
    return img


def draw(creature: dict) -> Image.Image:
    """Creature card JSON -> PIL illustration."""
    if not config.MODAL_FLUX_URL:
        return _placeholder(creature)

    import httpx

    body = {
        "prompt": _styled_prompt(creature),
        "seed": _seed_for(creature.get("species", creature.get("name", "x"))),
        "steps": config.FLUX_STEPS,
    }
    try:
        resp = httpx.post(
            config.MODAL_FLUX_URL, json=body, timeout=config.MODAL_TIMEOUT_S
        )
        resp.raise_for_status()
        png_b64 = resp.json()["png_b64"]
        return Image.open(io.BytesIO(base64.b64decode(png_b64))).convert("RGB")
    except Exception:
        # Never crash the demo on a network/cold-start hiccup.
        return _placeholder(creature)
