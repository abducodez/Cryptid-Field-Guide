"""Per-session bestiary state, with an optional communal HF Dataset sync.

The default is purely in-session (Gradio gr.State) so there is zero setup. The
communal bestiary (stretch) appends every discovery to a public HF Dataset via
CommitScheduler — the viral, ever-growing field guide.
"""

import base64
import io
from typing import List

from PIL import Image

from . import config, cards


def new() -> dict:
    return {"entries": []}


def add(session: dict, creature: dict, card: Image.Image) -> dict:
    session = session or new()
    entry = {
        "creature": creature,
        "card_png_b64": base64.b64encode(cards.to_png_bytes(card)).decode(),
    }
    session["entries"].append(entry)
    _maybe_sync_communal(entry)
    return session


def gallery(session: dict) -> List[Image.Image]:
    """Return card images for the gr.Gallery, newest first."""
    images = []
    for entry in reversed(session.get("entries", [])):
        png = base64.b64decode(entry["card_png_b64"])
        images.append(Image.open(io.BytesIO(png)).convert("RGB"))
    return images


# --- Communal bestiary (stretch) -------------------------------------------
_scheduler = None


def _maybe_sync_communal(entry: dict) -> None:
    if not config.HF_DATASET_REPO:
        return
    # Lazy: only wire up CommitScheduler when a repo is configured.
    # See https://huggingface.co/docs/huggingface_hub for CommitScheduler usage.
    # Intentionally a no-op stub until Day 2 stretch — keeps the import optional.
    return
