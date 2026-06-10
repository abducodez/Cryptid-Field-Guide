"""Train the style LoRA on Modal, then publish it to your HF profile.

Earns the Well-Tuned badge AND deepens the Modal "fine-tuning counts" criterion.
Budget ~30-60 min on one GPU. Run AFTER you have ~30 hand-picked, on-style
reference images in data/style_refs/ (see scripts/make_lora_dataset.py).

Two steps:

  1. Upload your curated images into the Modal Volume (once, from your laptop):
       modal volume put cryptid-style-refs ./data/style_refs /style_refs

  2. Train + publish:
       modal run modal_app/train_lora.py

The result is pushed to HF as HF_LORA_REPO below — set it to your own profile.
This wraps diffusers' official `train_dreambooth_lora_flux` example so we don't
hand-roll a training loop. Verify the base model id and example script path
against the diffusers version pinned in the image before the real run.
"""

import modal

# Trigger word baked into every training caption AND prepended to the style
# prefix at inference time. Keep it rare/unique so it doesn't collide with
# real tokens. Must match the trigger in prompts/flux_style_prefix.txt.
TRIGGER = "cryptidsketch"
BASE_MODEL_ID = "black-forest-labs/FLUX.2-Klein"  # verify on the Hub
HF_LORA_REPO = "you/cryptid-sketch-lora"  # <-- change to your HF profile

image = (
    modal.Image.debian_slim(python_version="3.11")
    .apt_install("git")
    .pip_install(
        "torch",
        "diffusers",
        "transformers",
        "accelerate",
        "peft",
        "datasets",
        "sentencepiece",
        "bitsandbytes",
        "huggingface_hub",
    )
    # Pull the official LoRA training example into the image.
    .run_commands(
        "git clone --depth 1 https://github.com/huggingface/diffusers /diffusers",
        "pip install -r /diffusers/examples/dreambooth/requirements_flux.txt",
    )
)
app = modal.App("cryptid-lora-train", image=image)

# Curated reference set lives here (populated with `modal volume put`, see above).
volume = modal.Volume.from_name("cryptid-style-refs", create_if_missing=True)


@app.function(
    gpu="A10G",
    timeout=60 * 90,
    volumes={"/data": volume},
    secrets=[modal.Secret.from_name("hf-token")],
)
def train():
    """Fine-tune a style LoRA on the curated refs and push it to the Hub."""
    import os
    import subprocess

    instance_dir = "/data/style_refs"          # images uploaded via `modal volume put`
    output_dir = "/data/lora_out"
    os.makedirs(output_dir, exist_ok=True)

    cmd = [
        "accelerate", "launch",
        "/diffusers/examples/dreambooth/train_dreambooth_lora_flux.py",
        f"--pretrained_model_name_or_path={BASE_MODEL_ID}",
        f"--instance_data_dir={instance_dir}",
        f"--output_dir={output_dir}",
        f"--instance_prompt=a {TRIGGER} naturalist field-guide sketch of a small creature",
        "--mixed_precision=bf16",
        "--resolution=768",
        "--train_batch_size=1",
        "--gradient_accumulation_steps=4",
        "--learning_rate=1e-4",
        "--lr_scheduler=constant",
        "--lr_warmup_steps=0",
        "--max_train_steps=500",
        "--seed=0",
        "--rank=16",
        # Publish straight to the Hub when training finishes.
        "--push_to_hub",
        f"--hub_model_id={HF_LORA_REPO}",
    ]
    print("Running:", " ".join(cmd))
    subprocess.run(cmd, check=True, env={**os.environ, "HF_HUB_ENABLE_HF_TRANSFER": "1"})
    volume.commit()
    print(f"\nDone. LoRA pushed to https://huggingface.co/{HF_LORA_REPO}")
    print(f"Set LORA_REPO = \"{HF_LORA_REPO}\" in modal_app/flux_service.py, then redeploy.")


@app.local_entrypoint()
def main():
    train.remote()
