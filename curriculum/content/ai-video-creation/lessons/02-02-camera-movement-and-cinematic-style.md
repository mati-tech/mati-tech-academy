---
title: Camera movement and cinematic style
module: 2
position: 2
minutes: 30
objectives:
  - Direct dolly, tracking, orbit and crane moves
  - Create a consistent visual style across clips
  - Avoid common AI motion artefacts
skills: [ai-video-generation, video-storytelling]
sources:
  - title: "Higgsfield"
    url: https://higgsfield.ai/
  - title: "Kling AI"
    url: https://kling.ai/
  - title: "StudioBinder: Camera movement techniques"
    url: https://www.studiobinder.com/blog/different-types-of-camera-movements-in-film/
---

## Why this matters

Movement is what makes generated footage feel cinematic rather than like an animated photo. Well-chosen camera moves guide attention and emotion; random ones make work look amateur. And a consistent style (light, colour, lens, grain) across all shots is what makes separate clips feel like one film.

## Directing camera moves

Describe the move explicitly, with direction and speed, and keep the subject's action simple:

| Goal | Prompt phrase |
| --- | --- |
| Build tension, focus | "slow dolly in towards her face" |
| Reveal a location | "camera cranes up from street level to reveal the skyline" |
| Follow action | "smooth tracking shot alongside the runner, same speed" |
| Hero product moment | "slow 180-degree orbit around the bottle, subject stays centred" |
| Realism, UGC | "handheld phone footage, slight natural shake" |
| Drama | "dolly zoom: camera moves back while zooming in, background stretches" |
| Calm | "locked-off static camera" |

Some tools offer **camera presets or controls** (for example Higgsfield's camera-motion presets, Kling's camera control, start/end-frame tools) that are more reliable than words. Combine one camera move with one subject action; two strong motions at once often produce artefacts.

## Style consistency

Decide a **look** before generating and repeat it in every prompt and reference image:

- **Format**: aspect ratio, resolution, clip length.
- **Lens and depth**: "35mm, shallow depth of field".
- **Light and palette**: "low-key, teal shadows, warm practical lights".
- **Texture**: "16mm film grain", "clean digital commercial".
- **Era and genre**: "1970s documentary", "modern luxury commercial", "Pixar-like 3D animation" (avoid naming living artists to copy their style).

Use a **style reference image** (a moodboard frame you generated) as an input where the tool allows it. In editing, a shared colour grade (lesson 5.3) unifies the remaining differences.

## Motion problems and fixes

| Problem | Fix |
| --- | --- |
| Rubbery or "floating" motion | Describe weight and speed ("heavy steps", "slow"), shorten the clip |
| Subject morphs during a move | Simpler move, image-to-video with a clean keyframe, shorter clip |
| Camera doesn't move as asked | Put the camera instruction first; use the tool's camera control |
| Background warps | Lower motion intensity, static background elements |
| Speed feels wrong | Retime in the editor (slow motion, speed ramp) |

## Matching moves in a sequence

Plan movement across cuts: a dolly in followed by a closer shot continues the energy; alternate static and moving shots for rhythm; match direction (a subject moving left to right should keep that screen direction across shots unless a change is intentional).

## Common mistakes

- **Orbiting everything**: overused moves lose impact.
- **Changing style words between shots.**
- **Two complex motions in one clip.**
- **Ignoring screen direction**, confusing viewers.

## Try it

Create a 30-second cinematic scene of four to six shots in one consistent style. Write your style block first, then a camera move and action for each shot, and note which shots are static and why.

Possible answer: Style block "Low-key night, teal shadows and warm tungsten practicals, 35mm, shallow depth of field, light film grain, 16:9". Shots: crane down over a harbour (reveal), static medium shot of a fisherman lighting a lamp (calm), slow dolly in on his face (tension), handheld close-up of hands pulling a rope (effort), tracking shot of the boat leaving (journey), static wide of the empty dock (ending).

## Summary

- Describe camera moves explicitly with direction and speed; use tool presets when available.
- Fix a style block (format, lens, light, palette, texture) and reuse it with style references.
- Keep motion simple per clip, plan movement and screen direction across shots, and fix speed in editing.

## Key terms

- **Dolly / tracking / orbit / crane:** Camera moves towards, alongside, around and up or down.
- **Style block:** Reused description of the visual look.
- **Moodboard:** Reference images defining a style.
- **Screen direction:** The direction subjects move across the frame.
- **Speed ramp:** Changing playback speed within a clip.
