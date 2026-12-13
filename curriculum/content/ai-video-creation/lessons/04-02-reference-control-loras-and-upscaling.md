---
title: Reference control, LoRAs and upscaling
module: 4
position: 2
minutes: 30
objectives:
  - Guide generation with ControlNet and reference images
  - Use LoRAs for styles and characters
  - Upscale and interpolate video
skills: [ai-video-generation]
sources:
  - title: "ComfyUI documentation: tutorials"
    url: https://docs.comfy.org/tutorials/basic/text-to-image
  - title: "ControlNet paper: Adding Conditional Control to Text-to-Image Diffusion Models"
    url: https://arxiv.org/abs/2302.05543
  - title: "LoRA paper: Low-Rank Adaptation of Large Language Models"
    url: https://arxiv.org/abs/2106.09685
---

## Why this matters

Prompts alone can't reliably control pose, layout or a specific face. Professional pipelines add **control signals** (poses, depth, edges), **reference images** (style, identity), **LoRAs** (small trained add-ons for a character or look) and **upscaling and interpolation** for delivery quality. These turn "lucky generations" into repeatable production.

## ControlNet and structural control

**ControlNet** (and similar control models) conditions generation on a structure extracted from a reference image:

| Control type | Extracted from reference | Use |
| --- | --- | --- |
| **Pose (OpenPose)** | Skeleton of body, hands, face | Same pose, different character or outfit |
| **Depth** | Distance map | Keep scene layout and perspective |
| **Canny / line art** | Edges | Keep exact shapes: products, logos, architecture |
| **Segmentation** | Regions | Control where sky, people, objects go |
| **Tile** | Low-res image | Add detail when upscaling |

In ComfyUI: load the reference → preprocessor node (for example a depth or pose estimator) → Apply ControlNet with a **strength** (0.4–0.8 usually leaves the model room to create) → KSampler. For video, control sequences (pose or depth per frame from a reference video) drive motion; current video models also offer built-in reference-to-video and motion transfer.

## Reference images for style and identity

- **IP-Adapter**-style nodes and modern edit models use an image as a prompt: copy the **style** or the **identity** of a subject.
- **Image editing models** (instruction-based editing) change one thing in an image ("same woman, now in a red coat at night") while keeping the rest: very useful for consistent keyframes.
- Combine: identity reference + pose control + text prompt for the scene.

## LoRAs

A **LoRA** (low-rank adaptation) is a small file (megabytes, not gigabytes) that adjusts a base model towards a **character, product, style or concept**. You can stack several with weights (for example character 0.8, style 0.5).

- **Using**: add a LoRA loader node between the checkpoint and the sampler; include its trigger word in the prompt.
- **Training your own**: 15–40 varied, high-quality images of the character or product (different angles, expressions, lighting), consistent captions, then train with a cloud trainer or tools like AI-Toolkit or kohya. A trained character LoRA is the most reliable way to keep a recurring character identical across many shots and projects.
- **Rights**: train only on images you own or have permission to use; never train on a real person without consent.

## Upscaling, interpolation and clean-up

- **Image upscaling**: model-based upscalers (for example ESRGAN-family models) or tile-based diffusion upscaling that adds detail.
- **Video upscaling**: from 720p to 1080p or 4K with video upscalers in ComfyUI or your generation tool (Flow offers 1080p upscales on paid plans).
- **Frame interpolation** (RIFE, FILM): creates in-between frames for smoother motion or slow motion (24 → 48/60 fps).
- **Face and hand fixes**: detail passes (detailers/inpainting) on problem areas.
- **Deflicker and stabilisation** in post (DaVinci Resolve).

## A repeatable multi-shot workflow

1. Character LoRA (or reference set) + style block.
2. For each shot: pose/depth control from a quick sketch or reference photo → keyframe at final aspect ratio.
3. Keyframe → image-to-video model (in ComfyUI or an external tool).
4. Upscale → interpolate → export with consistent naming.
5. Save the workflow JSON with all settings in your project repository.

## Common mistakes

- **ControlNet strength too high**, giving stiff, traced-looking results.
- **Over-stacking LoRAs** until images break.
- **Training on low-quality or unlicensed images.**
- **Upscaling flawed footage** instead of fixing it first.

## Try it

Build (or adapt from a template) a ComfyUI workflow that takes a pose reference and a character reference or LoRA and generates three keyframes of the same character in different poses, then upscales them. Document the settings that worked.

Possible answer: Load checkpoint → LoRA loader (character, 0.8) → prompts with trigger word and style block; Load Image (pose photo) → OpenPose preprocessor → Apply ControlNet (strength 0.6); latent 1344×768; KSampler (fixed seed per shot, 25 steps, CFG 5); VAE Decode → upscale model ×2 → Save. Three pose references give three consistent keyframes.

## Summary

- ControlNet-style control keeps pose, depth and shape; references transfer style and identity.
- LoRAs adapt models to characters, products and styles; train them on licensed, varied images.
- Upscale, interpolate and fix details for delivery; save the whole pipeline as a reusable workflow.

## Key terms

- **ControlNet:** Model that conditions generation on structure such as pose or depth.
- **Preprocessor:** Extracts the control map from a reference.
- **LoRA:** A small add-on that adapts a base model.
- **Upscaling:** Increasing resolution with added detail.
- **Frame interpolation:** Generating in-between frames.
