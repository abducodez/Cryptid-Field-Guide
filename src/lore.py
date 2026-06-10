"""Object JSON -> creature card JSON, via the same MiniCPM-V model (text pass)."""

import json

from . import config, vision
from .jsonutil import try_parse, coerce

CREATURE_DEFAULTS = {
    "name": "The Unseen Tenant",
    "species": "Ignotus domesticus",
    "rarity": "Common",
    "temperament": "Shy and faintly judgmental.",
    "diet": "Dust motes and forgotten intentions.",
    "habitat": "The small dark space behind everything.",
    "befriending_ritual": "Leave it undisturbed for three days, then nod once.",
    "field_notes": "Rarely photographed. Known mainly by the feeling of being watched.",
    "illustration_prompt": "a small shy translucent spirit with large curious eyes",
}


def generate(obj: dict) -> dict:
    """Object description -> creature card. One repair retry, then defaults."""
    prompt = config.load_prompt("creature_lore.txt")
    payload = prompt + "\n\nObject description:\n" + json.dumps(obj, ensure_ascii=False)

    raw = vision.chat(None, payload, config.LORE_TEMPERATURE)
    if try_parse(raw) is not None:
        return coerce(raw, CREATURE_DEFAULTS)

    repair = payload + "\n\nYour previous reply was not valid JSON:\n" + raw[:500]
    raw2 = vision.chat(None, repair, config.LORE_TEMPERATURE)
    return coerce(raw2, CREATURE_DEFAULTS)
