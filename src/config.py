"""Central knobs for the Cryptid Field Guide.

Everything tunable lives here so the rest of the code reads cleanly and the
demo-day fiddling happens in one place. Values are read from the environment
where it matters (secrets, the Modal URL) and fall back to sane defaults.
"""

import os
from pathlib import Path

# --- Paths -----------------------------------------------------------------
ROOT = Path(__file__).resolve().parent.parent
PROMPTS = ROOT / "prompts"
ASSETS = ROOT / "assets"

# --- Models ----------------------------------------------------------------
# Verified on the Hub 2026-06-10: 4.6 uses a dot, unlike 4_5's underscore.
VISION_MODEL_ID = os.getenv("VISION_MODEL_ID", "openbmb/MiniCPM-V-4.6")

# --- Modal image endpoint --------------------------------------------------
# Set this in the Space's secrets after `modal deploy`. Empty => illustrate.py
# returns a placeholder card so the rest of the pipeline still runs locally.
MODAL_FLUX_URL = os.getenv("MODAL_FLUX_URL", "")
MODAL_TIMEOUT_S = float(os.getenv("MODAL_TIMEOUT_S", "120"))

# --- Generation knobs ------------------------------------------------------
VISION_TEMPERATURE = 0.3   # accuracy for the photo -> object pass
LORE_TEMPERATURE = 0.9     # whimsy for the object -> creature pass
FLUX_STEPS = int(os.getenv("FLUX_STEPS", "8"))  # Klein is few-step; great for demo latency

# --- The sacred style lock (see CLAUDE.md §"Style lock") -------------------
def style_prefix() -> str:
    return (PROMPTS / "flux_style_prefix.txt").read_text(encoding="utf-8").strip()


def load_prompt(name: str) -> str:
    return (PROMPTS / name).read_text(encoding="utf-8").strip()


# --- Communal bestiary (stretch) -------------------------------------------
HF_DATASET_REPO = os.getenv("HF_DATASET_REPO", "")  # e.g. "you/cryptid-bestiary"
