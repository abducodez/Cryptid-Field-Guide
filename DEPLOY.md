# DEPLOY — run it end to end

Three things to stand up, in order:

1. **Modal** — serves FLUX (image generation) and runs the LoRA training.
2. **Hugging Face Space** — runs the Gradio app + MiniCPM-V (vision + lore).
3. **Wire them** — paste the Modal URL into the Space as a secret.

You can demo the app with **only step 2** (illustrations fall back to a drawn
placeholder). Modal just upgrades the placeholder into a real FLUX sketch.

---

## 0. One-time accounts & CLIs

```bash
pip install modal huggingface_hub
modal token new          # opens browser, links your Modal account
huggingface-cli login    # paste a HF token with WRITE scope
```

Create the two secrets the deployments expect:

```bash
# Modal needs your HF token to pull gated models (FLUX, MiniCPM).
modal secret create hf-token HF_TOKEN=hf_xxxxxxxx
```

> **Gated models:** open the model pages on the Hub and click *Agree to access*
> for `black-forest-labs/FLUX.2-Klein` and `openbmb/MiniCPM-V-4_6` **before**
> deploying, or the first load 401s. Confirm those exact repo ids on the Hub —
> they are best-guess strings in `config.py` / `flux_service.py`.

---

## 1. Modal — deploy FLUX (image service)

```bash
modal deploy modal_app/flux_service.py
```

Modal prints a URL ending in `.modal.run` — that is your `MODAL_FLUX_URL`.
Smoke-test it (the first call cold-starts; give it a minute):

```bash
curl -X POST "https://<your-app>--flux-generate.modal.run" \
     -H 'Content-Type: application/json' \
     -d '{"prompt":"a tiny mossy doorknob gnome, naturalist sketch","steps":8}' \
  | python3 -c "import sys,json; print('png bytes:', len(json.load(sys.stdin)['png_b64']))"
```

If that prints a byte count, FLUX is live. Keep the URL.

> The `@modal.cls` keeps a container warm for `scaledown_window=300`s. Hit the
> endpoint once right before recording the demo so judging never eats a cold start.

---

## 2. Hugging Face — deploy the Space (the app + MiniCPM-V)

Create a **Gradio Space** with a **GPU** runtime (ZeroGPU is ideal and the
`@spaces.GPU` decorator targets it). Then push this repo to it:

```bash
# In the Space settings, copy its git URL, then:
git remote add space https://huggingface.co/spaces/<org-or-you>/cryptid-field-guide
git push space main
```

In the Space's **Settings → Variables and secrets**, add:

| Name             | Value                                   | Required |
|------------------|-----------------------------------------|----------|
| `MODAL_FLUX_URL` | the `.modal.run` URL from step 1        | no*      |
| `HF_TOKEN`       | a read token (pulls gated MiniCPM-V)    | yes      |
| `HF_DATASET_REPO`| `you/cryptid-bestiary` (communal, stretch) | no    |

\* Without `MODAL_FLUX_URL` the app still runs — `illustrate.draw` returns the
placeholder card. Set it to get real FLUX art.

The Space builds from `requirements.txt` and launches `app.py` automatically
(both are declared in the README front-matter). First boot downloads MiniCPM-V,
so give it a few minutes; watch the build logs.

---

## 3. Run it locally (optional, for development)

No GPU? The ML models won't load, but the **artifact path** (lore defaults →
card → bestiary) works, which is enough to iterate on layout and the UI:

```bash
python3 -m venv .venv && .venv/bin/pip install pillow httpx
.venv/bin/python -c "from src import illustrate, cards, lore; \
  c=lore.CREATURE_DEFAULTS; print(len(cards.to_png_bytes(cards.compose(c, illustrate.draw(c)))), 'bytes')"
```

On a **GPU box** you can run the whole thing for real:

```bash
pip install -r requirements.txt
export MODAL_FLUX_URL=https://<your-app>.modal.run   # optional
export HF_TOKEN=hf_xxxxxxxx
python app.py     # Gradio UI on http://localhost:7860
```

The `@spaces.GPU` decorator is skipped automatically when `spaces` isn't
importable (see `app.py`), so a plain CUDA box works without changes.

---

## 4. The custom UI (`ui/`) — Off-Brand badge

`ui/` is a static parchment frontend that calls the same named Gradio endpoint
(`/discover`). It does **not** change the pipeline. To use it, serve `ui/`
statically and point `ui/app.js` at your Space's `/run/discover` (or
`/gradio_api/...`) URL. The stock `gr.Blocks` UI in `app.py` is the fallback and
is itself a complete, demoable submission.

---

## 5. LoRA training — Well-Tuned badge (Day 2)

```bash
# 1. Generate candidate images, then HAND-PICK ~30 on-style ones into data/style_refs/
MODAL_FLUX_URL=https://<your-app>.modal.run python scripts/make_lora_dataset.py

# 2. Upload the curated set into the Modal Volume
modal volume put cryptid-style-refs ./data/style_refs /style_refs

# 3. Train + auto-publish to your HF profile (edit HF_LORA_REPO in the file first)
modal run modal_app/train_lora.py
```

When it finishes it pushes to `huggingface.co/<HF_LORA_REPO>`. Then set
`LORA_REPO` in `modal_app/flux_service.py` to that id and redeploy
(`modal deploy modal_app/flux_service.py`) so inference uses the tightened style.
The trigger word `cryptidsketch` is already baked into
`prompts/flux_style_prefix.txt`, so every inference prompt activates the LoRA.

---

## End-to-end checklist

1. `modal deploy modal_app/flux_service.py` → curl returns `png_b64`. ✅
2. Push repo to a GPU Space; set `HF_TOKEN` + `MODAL_FLUX_URL`. ✅
3. Open the Space, upload a photo → a parchment card appears in the bestiary. ✅
4. (Day 2) `modal run modal_app/train_lora.py` → LoRA on your HF profile, then
   redeploy FLUX with `LORA_REPO` set. ✅
5. Re-test the Space **cold** in a fresh incognito session before submitting.
