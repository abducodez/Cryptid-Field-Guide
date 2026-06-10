"""Generate and curate the ~30-image style training set for the LoRA.

Workflow:
  1. Run a spread of creature prompts through the Modal FLUX endpoint with the
     frozen style prefix (prompts/flux_style_prefix.txt).
  2. Save candidates to data/style_refs/.
  3. HAND-PICK the most on-style, most consistent ~30 — quality over quantity.
     The LoRA is only as consistent as the worst image you keep.

Usage:
  MODAL_FLUX_URL=https://... python scripts/make_lora_dataset.py
"""

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src import config, illustrate  # noqa: E402

SAMPLE_CREATURES = [
    "a small translucent wisp with a kettle-spout nose and curling steam whiskers",
    "a fuzzy round dust-sprite with twig limbs and lantern eyes",
    "a sleek spoon-tailed drawer-dweller with silver whiskers",
    "a mossy doorknob gnome with a brass-ring crown",
    "a flickering candle-moth with wax-drip wings",
    "a plump teapot toad with a curled handle tail",
]

OUT = config.ROOT / "data" / "style_refs"


def main():
    if not config.MODAL_FLUX_URL:
        raise SystemExit("Set MODAL_FLUX_URL to your deployed Modal endpoint first.")
    OUT.mkdir(parents=True, exist_ok=True)
    for i, desc in enumerate(SAMPLE_CREATURES):
        img = illustrate.draw({"species": f"sample-{i}", "illustration_prompt": desc})
        path = OUT / f"sample_{i:02d}.png"
        img.save(path)
        print("wrote", path)
    print(f"\nNow hand-pick the best into a clean training set under {OUT}.")


if __name__ == "__main__":
    main()
