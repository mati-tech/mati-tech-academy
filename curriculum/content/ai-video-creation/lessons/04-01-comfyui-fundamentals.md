---
title: ComfyUI fundamentals
module: 4
position: 1
minutes: 30
objectives:
  - Explain nodes, models and connections
  - Run and modify an image-generation workflow
  - Use Comfy Cloud without a powerful GPU
skills: [ai-video-generation]
sources:
  - title: "ComfyUI documentation"
    url: https://docs.comfy.org/
  - title: "Comfy Cloud: getting started"
    url: https://docs.comfy.org/get_started/cloud
  - title: "Comfy blog: Free tier arrives in Comfy Cloud"
    url: https://blog.comfy.org/p/free-tier-arrives-in-comfy-cloud
---

## Why this matters

Web generators are quick but you control only what their interface exposes. **ComfyUI** is a free, open-source, node-based tool where you build the generation pipeline yourself: choose models, chain steps, add references, upscaling and video models, and save the whole thing as a reusable workflow. It's the professional's "workshop" for repeatable, controllable production, and it's where many new open models appear first.

## Running ComfyUI

- **Locally**: needs a capable NVIDIA GPU (ideally 8 GB+ VRAM for images, 12–24 GB+ for video models). Not realistic on a laptop with 1–2 GB of video memory.
- **Comfy Cloud** (official): runs in the browser on powerful server GPUs with popular models preinstalled. Comfy announced a free tier with a monthly credit allowance; paid plans start at about $20 per month. Check current limits on the pricing page.
- Other hosted options: RunComfy, cloud GPU rentals (pay per hour).

## Core ideas

A **workflow** is a graph of **nodes** connected by wires. Data flows from left to right. Each node has typed inputs and outputs (colours show types).

The basic text-to-image workflow:

```text
[Load Checkpoint] ──MODEL──────────────────────────────┐
       │ ──CLIP──> [CLIP Text Encode: positive prompt] ─┤
       │ ──CLIP──> [CLIP Text Encode: negative prompt] ─┤
       │                    [Empty Latent Image 1024x576]┤
       │                                                 v
       │                                            [KSampler] (seed, steps, cfg, sampler)
       └──VAE──────────────> [VAE Decode] <──LATENT─────┘
                                   │
                               [Save Image]
```

- **Checkpoint**: the model file (for example an SDXL or Flux-family model).
- **CLIP Text Encode**: turns prompt text into conditioning.
- **Latent image**: the empty "canvas" in the model's compressed space; its size sets resolution and aspect ratio.
- **KSampler**: the generation step. Key settings: **seed**, **steps** (quality vs time, often 20–30), **CFG** (how strictly to follow the prompt, often 3–7), **sampler** and **scheduler**.
- **VAE Decode**: converts the latent result into a viewable image.

## Working with workflows

- Start from **templates** (Workflow → Browse templates): text-to-image, image-to-image, inpainting, upscaling, image-to-video.
- **Queue** a run; results appear in the queue/history and output folder.
- **Change one parameter** and rerun; nodes whose inputs haven't changed are cached, so only the changed part recomputes.
- Workflows are **JSON**: save, version (Git) and share them. Dragging a generated PNG into ComfyUI restores the workflow that made it (it's stored in the image metadata).
- **Custom nodes** add features (video helpers, face tools); on local installs manage them with ComfyUI-Manager and install only trusted ones (they're code running on your machine).
- **Groups and subgraphs** keep large workflows tidy; **primitive nodes** expose key settings (prompt, seed) in one place.

## Models and licences

Models differ in quality, speed, style and **licence**. Some allow commercial use; others are research-only or require paid licences for businesses. Check the model card before using outputs in client work.

## Common mistakes

- **Trying to run video models locally** on weak hardware.
- **Changing many settings at once.**
- **Installing unknown custom nodes** without checking them.
- **Ignoring model licences.**

## Try it

In Comfy Cloud (or a local install), open the text-to-image template and generate a 16:9 image of your character. Then change only the seed four times, then only the CFG (3, 5, 7), and describe the effects. Save the workflow JSON.

Possible answer: different seeds give different compositions and faces with the same prompt; low CFG gives softer, more varied images that follow the prompt loosely, high CFG follows the prompt more literally but can look over-saturated or harsh; a CFG around 4–6 is often a good balance for many models. The saved JSON can be reloaded to reproduce the setup.

## Summary

- ComfyUI builds generation pipelines from nodes; workflows are reusable JSON.
- The core chain: checkpoint, text encoders, latent, KSampler, VAE decode, save.
- Use Comfy Cloud without a strong GPU; experiment one parameter at a time; check model licences and custom nodes.

## Key terms

- **Node:** A processing step in a ComfyUI graph.
- **Workflow:** A saved graph of nodes.
- **Checkpoint:** A model file.
- **KSampler:** Node that runs the diffusion sampling.
- **CFG:** How strongly generation follows the prompt.
