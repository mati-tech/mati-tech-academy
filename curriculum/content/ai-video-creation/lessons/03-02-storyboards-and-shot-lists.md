---
title: Storyboards and shot lists
module: 3
position: 2
minutes: 30
objectives:
  - Break a script into shots
  - Create a storyboard with AI keyframes
  - Write a shot list that drives generation
skills: [video-storytelling, ai-video-generation]
sources:
  - title: "StudioBinder: How to make a storyboard"
    url: https://www.studiobinder.com/blog/how-to-make-a-storyboard/
  - title: "StudioBinder: What is a shot list"
    url: https://www.studiobinder.com/blog/how-to-make-a-shot-list/
  - title: "Google Flow Help"
    url: https://support.google.com/flow/
---

## Why this matters

A storyboard turns a script into pictures before you spend credits on video. It shows whether the story reads visually, whether shots cut together and how long the film really is. A shot list turns those pictures into a production plan: exactly what to generate, with which prompt and reference.

## Breaking a script into shots

Read each scene and ask: what must the viewer see, in what order, and how close? Typical coverage for a moment:

1. **Establishing wide**: where we are.
2. **Medium**: who's there and what they're doing.
3. **Close-ups**: emotion and important details.
4. **Insert / cutaway**: hands, objects, reactions.

For a one-minute film expect **8–15 shots** of 3–8 seconds. Short social videos change shot every 1–3 seconds.

## The AI storyboard

1. For each shot, write an image prompt using your style block and character references.
2. Generate frames at the final aspect ratio; choose one per shot.
3. Lay them out in order (a slide deck, Miro, Milanote, a spreadsheet with thumbnails, or a printed grid) with the shot number, duration, camera move and any dialogue or sound under each frame.
4. Read it like a comic: does the story make sense without words? Are shot sizes varied? Does screen direction stay consistent?
5. Make an **animatic**: put the frames on a timeline in DaVinci Resolve with temporary narration and music to test timing before generating video.

The chosen storyboard frames often become the **keyframes** for image-to-video, so this work is not wasted.

## The shot list

A shot list is the table you work from during generation:

| # | Shot | Camera | Action / motion prompt | Refs | Dur | Audio | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | EWS lighthouse in storm | Drone push in | Waves crash, beam sweeps | style, lighthouse | 5s | Storm | Done (take 3) |
| 2 | MCU Thomas at gauge | Static | Taps gauge, frowns | Thomas, room | 4s | Hum | Generating |
| 3 | CU generator | Static | Coughs, stops, lights die | room | 3s | Engine dies | To do |
| 4 | MS Thomas grabs lamp | Handheld | Grabs lamp, runs | Thomas | 4s | "Not tonight." | To do |

Add columns for tool, model, seed and chosen take as you work. This becomes your production log and makes re-generation easy if a client asks for changes.

## Planning for efficient generation

- Group shots by **location and character** to reuse references and settings.
- Mark **must-have hero shots** (spend more takes) and **simple shots** (one or two takes).
- Note which shots can be **stills with motion** (slow zoom in editing) or covered by **stock** or graphics.
- Estimate credits per shot × takes; compare with your budget.

## Common mistakes

- **Skipping the storyboard** and discovering story problems after generating video.
- **All shots the same size.**
- **No durations**, so the film runs far longer or shorter than planned.
- **Not tracking takes and settings.**

## Try it

Turn your one-minute script from the previous lesson into a storyboard of 8–12 frames and a shot list with the columns above, then build an animatic and check the total length.

Possible answer: For the street-musician story: 1 EWS city square at dusk; 2 MS musician opens violin case; 3 CU café owner frowning; 4 CU bow touching strings; 5 WS people walking past; 6 MCU child stops; 7 CU child's smile; 8 WS crowd gathering; 9 MS owner listening, arms crossed; 10 CU owner places a coffee cup beside her; 11 WS applause, end title. Durations total about 60 seconds in the animatic.

## Summary

- Break scenes into establishing, medium, close and insert shots with durations.
- Generate storyboard frames, lay them out, and test timing with an animatic.
- A shot list with prompts, references, durations, audio and status drives efficient generation.

## Key terms

- **Storyboard:** A sequence of images showing each shot.
- **Shot list:** A table describing every shot to produce.
- **Animatic:** A timed storyboard with temporary sound.
- **Coverage:** The set of shots filmed for a scene.
- **Insert:** A close shot of a detail.
