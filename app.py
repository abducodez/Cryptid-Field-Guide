"""Gradio entrypoint / orchestrator for the Household Cryptid Field Guide.

Ship THIS stock-Gradio version first (it already satisfies the live-demo
requirement). The custom UI in ui/ replaces the front later by calling the
named `discover` endpoint — without touching this pipeline.
"""

import gradio as gr

try:
    import spaces  # noqa: F401  (only present on HF Spaces / ZeroGPU)

    HAS_SPACES = True
except ImportError:  # local dev
    HAS_SPACES = False

from src import vision, lore, illustrate, cards, bestiary


def _discover_impl(photo, session):
    obj = vision.describe(photo)        # MiniCPM-V pass 1 (vision)
    creature = lore.generate(obj)       # MiniCPM-V pass 2 (text)
    art = illustrate.draw(creature)     # Modal FLUX -> PNG
    card = cards.compose(creature, art) # parchment card
    session = bestiary.add(session, creature, card)
    return card, bestiary.gallery(session), session


if HAS_SPACES:
    import spaces

    @spaces.GPU(duration=60)
    def discover(photo, session):
        return _discover_impl(photo, session)
else:
    def discover(photo, session):
        return _discover_impl(photo, session)


def build() -> gr.Blocks:
    with gr.Blocks(title="Household Cryptid Field Guide") as demo:
        gr.Markdown("# 🔍 Household Cryptid Field Guide")
        gr.Markdown("Photograph any object to reveal the tiny spirit that inhabits it.")
        session = gr.State(bestiary.new())
        with gr.Row():
            with gr.Column():
                photo = gr.Image(sources=["webcam", "upload"], type="pil", label="Specimen")
                go = gr.Button("Reveal the spirit", variant="primary")
            with gr.Column():
                card_out = gr.Image(label="Field guide entry")
        gallery = gr.Gallery(label="Your bestiary", columns=4)
        go.click(
            discover,
            inputs=[photo, session],
            outputs=[card_out, gallery, session],
            api_name="discover",  # named endpoint for the custom UI
        )
    return demo


if __name__ == "__main__":
    build().launch()
