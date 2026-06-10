"""FLUX.2 Klein (4B) served as a Modal web endpoint.

Deploy:   modal deploy modal_app/flux_service.py
Then put the printed endpoint URL into the Space secret MODAL_FLUX_URL.

`scaledown_window=300` keeps a container warm through demo/judging bursts —
hit the endpoint once right before recording the demo to dodge cold starts.

The distilled klein-4B variant is few-step (great for demo latency) and
Apache 2.0. `DiffusionPipeline.from_pretrained` auto-resolves the Flux2
pipeline class from the repo.
"""

import modal

image = (
    modal.Image.debian_slim()
    .pip_install(
        "diffusers",
        "transformers",
        "torch",
        "accelerate",
        "sentencepiece",
        "fastapi[standard]",
        "peft",
    )
)
app = modal.App("cryptid-flux", image=image)

FLUX_MODEL_ID = "black-forest-labs/FLUX.2-klein-4B"  # verified on the Hub 2026-06-10
LORA_REPO = ""  # set to "you/cryptid-sketch-lora" after Day 2 training


@app.cls(
    gpu="L40S",
    scaledown_window=300,
    secrets=[modal.Secret.from_name("hf-token")],
)
class Flux:
    @modal.enter()
    def load(self):
        import torch
        from diffusers import DiffusionPipeline

        self.pipe = DiffusionPipeline.from_pretrained(
            FLUX_MODEL_ID, torch_dtype=torch.bfloat16
        ).to("cuda")
        if LORA_REPO:
            self.pipe.load_lora_weights(LORA_REPO)

    def _generator(self, seed):
        import torch

        if seed is None:
            return None
        return torch.Generator(device="cuda").manual_seed(int(seed))

    @modal.fastapi_endpoint(method="POST")
    def generate(self, body: dict):
        import base64
        import io

        image = self.pipe(
            prompt=body["prompt"],
            num_inference_steps=body.get("steps", 8),
            generator=self._generator(body.get("seed")),
        ).images[0]
        buf = io.BytesIO()
        image.save(buf, "PNG")
        return {"png_b64": base64.b64encode(buf.getvalue()).decode()}
