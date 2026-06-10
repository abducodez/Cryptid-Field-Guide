---
title: Household Cryptid Field Guide
emoji: 🔍
colorFrom: yellow
colorTo: green
sdk: gradio
app_file: app.py
pinned: false
tags:
  - build-small
  - track-thousand-token-wood
  - badge-tiny-titan
  - badge-off-brand
  - badge-well-tuned
  - badge-best-demo
  - prize-openbmb
  - prize-modal
  - prize-codex
---

<!-- ⚠️ Copy the EXACT tag spellings from the hackathon submission page.
     The tags above are placeholders modelled on the spec. -->

# 🔍 Household Cryptid Field Guide

Photograph any mundane object and meet the tiny spirit that secretly inhabits
it — rendered as a 19th-century naturalist's field-guide entry: name, mock-Latin
species, temperament, diet, habitat, rarity, and how to befriend it. Each entry
is illustrated in a locked hand-sketched style and saved to your bestiary as a
shareable parchment card.

## How it works

1. **See** — MiniCPM-V 4.6 (~1.3B) reads the photo into a structured object JSON.
2. **Imagine** — the same model writes the creature's field-guide lore.
3. **Draw** — FLUX.2 Klein (4B) on Modal illustrates it in a style-locked sketch.
4. **Collect** — Pillow composites a parchment card; it joins your bestiary.

## Why small is the point

Every model is **≤ 4B parameters** (MiniCPM-V 1.3B + FLUX.2 Klein 4B), so the
whole app qualifies for Tiny Titan and never approaches the per-model cap. A
1.3B model's gentle hallucination *is* the product, not a bug.

## Tech stack

- **MiniCPM-V 4.6** (OpenBMB) on ZeroGPU — vision + lore, in-Space and load-bearing.
- **FLUX.2 Klein 4B** on **Modal** — image inference **and** a published style LoRA.
- **Gradio** Space + a custom parchment frontend (`ui/`).

## Links

- 🎥 Demo video: _<link>_
- 📣 Social post: _<link>_
- 🎨 Published style LoRA: _<link to your HF profile>_
- 🛠️ Modal usage: FLUX.2 Klein inference + LoRA training both run on Modal.
- 💻 Built with Codex from Day 1 (see commit history).

---

See **DEPLOY.md** to stand it up end to end (Modal + HF Space + local), and
**CLAUDE.md** for architecture, commands, and the day-by-day build plan.
