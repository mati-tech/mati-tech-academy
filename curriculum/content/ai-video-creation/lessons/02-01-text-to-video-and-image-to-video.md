---
title: Text-to-video and image-to-video
module: 2
position: 1
minutes: 30
objectives:
  - Choose between text-to-video and image-to-video
  - Generate keyframes and animate them
  - Manage credits and generation limits
skills: [ai-video-generation]
sources:
  - title: "Google Flow Help"
    url: https://support.google.com/flow/
  - title: "Google Flow Help: Manage your Google Flow credits"
    url: https://support.google.com/flow/answer/16526234
  - title: "Google DeepMind: Veo"
    url: https://deepmind.google/models/veo/
---

## Why this matters

There are two basic ways to get a clip: describe it and let the model invent everything (**text-to-video**), or design the exact first frame and let the model animate it (**image-to-video**). Professionals mostly use the second, because it gives control over composition, character and style, and wastes far fewer credits.

## Text-to-video

You write a prompt; the model creates the whole clip, including composition and (in some models) sound.

- **Good for:** exploration, establishing shots, abstract or atmospheric footage, quick ideas.
- **Weaknesses:** less control over exactly how people and products look; each generation differs, so consistency across shots is hard.

## Image-to-video

1. Generate (or design, photograph or draw) a **keyframe** image with the exact framing, character and lighting you want.
2. Give it to the video model with a **motion prompt** describing only what should move and how the camera moves: "The rider accelerates away from camera, rain intensifies, slow dolly back."
3. Some tools accept a **start and end frame** ("frames to video"), so the clip moves from one designed image to another: great for transitions and product reveals.

Because the first frame is fixed, results match your storyboard and stay consistent between shots that share references.

## A practical generation loop

1. **Images first**: generate 4–8 keyframe options per shot (cheap), choose the best, fix details (inpainting, upscaling).
2. **Animate** the chosen frames with short, clear motion prompts; generate 2–4 takes.
3. **Review** at full size: hands, faces, physics, flicker, text, background changes.
4. **Extend** if needed (scene extension continues a clip from its last frame) or regenerate.
5. **Download and name** files immediately: `shot04_take02_veo-lite_720p.mp4`.

## In Google Flow

Flow is Google's AI filmmaking tool built around Veo models. In it you can create from text, from images used as ingredients or frames, extend scenes and arrange clips in a scene builder. As of December 2026:

- Non-subscribers receive **50 credits per day**; unused credits don't roll over.
- A 4–8 second 720p **Veo 3.1 Lite** clip costs 10 credits for non-Ultra users, so a free day covers about five video takes, or more short low-resolution clips with the cheaper model.
- During peak hours (roughly 14:00–17:00 UTC) free users may be unable to generate video but can still generate images.
- Longer videos, extensions and 1080p upscales need a paid plan.

These numbers change; check the credit display in Flow's settings before planning. Other tools (Kling, Runway, Higgsfield, PixVerse) have their own credit systems and free trials; their strengths are covered in the next lessons.

## Reading the result critically

Common artefacts to reject or fix: morphing faces between frames, extra or merged fingers, objects passing through each other, sudden background changes, garbled text, "floaty" motion without weight, flicker. Shorter clips and simpler actions reduce them; editing can hide many (cut before the problem).

## Common mistakes

- **Text-to-video for every shot**, then struggling with consistency.
- **Motion prompts that re-describe the whole image** instead of the movement.
- **Animating unreviewed keyframes** with visible flaws.
- **Losing track of files and settings.**

## Try it

Plan a 20-second montage of four shots. For each shot write a keyframe image prompt and a separate motion prompt, and estimate the credits needed for two takes per shot with your tool's current prices.

Possible answer: e.g. Shot 1 keyframe "Extreme wide shot of a misty pine forest at dawn, golden rays through fog, photorealistic, 16:9"; motion "slow drone push forward over the treetops, fog drifting". With Veo 3.1 Lite at 10 credits per clip: 4 shots × 2 takes × 10 = 80 credits, i.e. two free days in Flow (plus a few image generations).

## Summary

- Text-to-video invents everything; image-to-video animates a keyframe you control.
- Work images first, then animate the best frames with motion-only prompts; review critically.
- Budget credits per shot and take; free limits change, so check them.

## Key terms

- **Text-to-video:** Generating a clip from a prompt alone.
- **Image-to-video:** Animating a starting image.
- **Motion prompt:** Describes movement and camera only.
- **Scene extension:** Continuing a clip from its last frame.
- **Artefact:** A visual error introduced by generation.
