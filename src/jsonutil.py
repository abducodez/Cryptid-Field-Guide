"""Robust JSON extraction for small-model output.

A 1.3B model breaks strict JSON ~5-10% of the time. The app must NEVER show a
stack trace, so parsing degrades gracefully:
  1. strip markdown fences and preamble, try json.loads
  2. grab the outermost {...} span and try again
  3. caller is expected to retry once (prompt + error), then fall back to a
     defaulted dict so the pipeline always produces *something*.
"""

import json
import re
from typing import Optional


def _strip_fences(text: str) -> str:
    text = text.strip()
    # ```json ... ``` or ``` ... ```
    fence = re.match(r"^```(?:json)?\s*(.*?)\s*```$", text, re.DOTALL)
    if fence:
        return fence.group(1).strip()
    return text


def try_parse(text: str) -> Optional[dict]:
    """Best-effort parse. Returns a dict or None — never raises."""
    if not text:
        return None
    candidate = _strip_fences(text)
    for attempt in (candidate, _outermost_object(candidate)):
        if not attempt:
            continue
        try:
            value = json.loads(attempt)
            if isinstance(value, dict):
                return value
        except (json.JSONDecodeError, ValueError):
            continue
    return None


def _outermost_object(text: str) -> Optional[str]:
    start = text.find("{")
    end = text.rfind("}")
    if start == -1 or end == -1 or end <= start:
        return None
    return text[start : end + 1]


def coerce(text: str, defaults: dict) -> dict:
    """Parse `text`; fill any missing keys from `defaults`. Always a dict."""
    parsed = try_parse(text) or {}
    return {key: parsed.get(key, default) for key, default in defaults.items()}
