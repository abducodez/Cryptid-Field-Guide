"""Vision + lore via a single MiniCPM-V model (loaded once, used twice).

Keeping the OpenBMB model in-Space and load-bearing for BOTH the vision pass
and the lore pass is deliberate: it is the core of the experience (OpenBMB
prize) and it is one GPU load, not two.

The model is loaded lazily inside the ZeroGPU worker. Import-time must stay
cheap so the Space boots fast.
"""

import threading
from typing import Optional

from . import config

_model = None
_tokenizer = None
_lock = threading.Lock()


def _ensure_loaded():
    """Load MiniCPM-V once. Called inside the @spaces.GPU context."""
    global _model, _tokenizer
    if _model is not None:
        return _model, _tokenizer
    with _lock:
        if _model is None:
            import torch
            from transformers import AutoModel, AutoTokenizer

            _tokenizer = AutoTokenizer.from_pretrained(
                config.VISION_MODEL_ID, trust_remote_code=True
            )
            _model = (
                AutoModel.from_pretrained(
                    config.VISION_MODEL_ID,
                    trust_remote_code=True,
                    torch_dtype=torch.bfloat16,
                )
                .eval()
                .cuda()
            )
    return _model, _tokenizer


def chat(image: Optional[object], prompt: str, temperature: float) -> str:
    """Run one MiniCPM-V turn. `image` may be None for text-only (lore) passes."""
    model, tokenizer = _ensure_loaded()
    content = [image, prompt] if image is not None else [prompt]
    msgs = [{"role": "user", "content": content}]
    return model.chat(
        msgs=msgs,
        tokenizer=tokenizer,
        sampling=True,
        temperature=temperature,
    )


# Default object description used when the model output is unusable.
OBJECT_DEFAULTS = {
    "object": "a mysterious household object",
    "materials": ["unknown"],
    "condition": "well-loved",
    "setting": "a quiet corner of the home",
    "notable_details": [],
    "mood": "enigmatic",
}


def describe(image) -> dict:
    """Photo -> structured object JSON (with one repair retry)."""
    from .jsonutil import try_parse, coerce

    prompt = config.load_prompt("vision_extract.txt")
    raw = chat(image, prompt, config.VISION_TEMPERATURE)
    if try_parse(raw) is not None:
        return coerce(raw, OBJECT_DEFAULTS)

    # Retry once with the broken output fed back in.
    repair = prompt + "\n\nYour previous reply was not valid JSON:\n" + raw[:500]
    raw2 = chat(image, repair, config.VISION_TEMPERATURE)
    return coerce(raw2, OBJECT_DEFAULTS)
