---
title: Editing in DaVinci Resolve
module: 5
position: 1
minutes: 30
objectives:
  - Set up projects and timelines
  - Cut to music with good pacing
  - Use transitions and titles with restraint
skills: [video-post-production, video-storytelling]
sources:
  - title: "Blackmagic Design: DaVinci Resolve training"
    url: https://www.blackmagicdesign.com/products/davinciresolve/training
  - title: "About DaVinci Resolve 20"
    url: https://www.blackmagicdesign.com/support/content/readme/b2ed24d7ddaf4ed9a639be3a63e7f484
  - title: "DaVinci Resolve"
    url: https://www.blackmagicdesign.com/products/davinciresolve
---

## Why this matters

Editing is where AI clips become a film. Choosing which seconds to use, in what order and at what rhythm decides whether viewers feel tension, excitement or nothing. Editing also hides generation flaws. DaVinci Resolve is a professional editor, colour and audio suite whose free version is enough for everything in this course.

## Setting up

1. Download Resolve (free) from Blackmagic Design; check system requirements (a GPU helps; on weak PCs lower playback resolution or use proxies).
2. **Project settings** before importing: timeline resolution (1920×1080 for 16:9 or 1080×1920 for 9:16), frame rate (24 fps for a cinematic look, 25/30 for social; match your generated clips), colour management defaults.
3. **Import** media into bins: `Generations`, `Audio`, `Music`, `Graphics`.
4. Resolve's **pages**: Media, Cut (fast editing), **Edit** (full timeline), Fusion (effects), **Color**, **Fairlight** (audio), **Deliver** (export).

## Basic editing workflow

1. **Assembly**: place selected takes in story order (from your shot list).
2. **Rough cut**: trim each clip to its best part; remove anything that doesn't serve the story.
3. **Fine cut**: adjust rhythm, add cutaways, smooth continuity.
4. **Picture lock**: no more timing changes; then sound, colour and titles.

Essential tools: blade/split (Ctrl/Cmd+B), ripple delete, trim edit mode, J/K/L playback shortcuts, markers, speed change and **retime curves** (slow motion, speed ramps), stabilisation, **Smart Reframe** (Studio) or manual reframing for 9:16.

## Pacing and cutting to music

- **Cut on the beat** for energetic edits: add markers on beats (press M while the music plays) and snap cuts to them; for emotional scenes cut on phrases rather than every beat.
- **Vary shot length**: fast sequences of 0.5–1.5 s for action and ads; 3–6 s for mood.
- **Cut on action** and **J/L-cuts** (sound leads or trails the picture) make edits invisible.
- **Leave breathing room** after important moments.
- **Social first seconds**: the strongest image first; no slow logo intros.
- Use each AI clip only as long as it holds up; cut before artefacts appear.

## Transitions, titles and effects

- Mostly **hard cuts**; dissolves for time passing; fades to/from black at start and end.
- **Titles**: few, readable, consistent font; safe margins (platform buttons cover parts of 9:16 frames, especially the bottom and right).
- **Effects**: film grain and subtle vignette unify AI footage; avoid flashy presets.
- Recent Resolve versions include AI-assisted tools (for example voice isolation, transcription, script-based editing); some features need the paid Studio version.

## Versions and organisation

Duplicate timelines before big changes (`edit_v1`, `edit_v2_client-notes`); export review copies with timecode burned in for feedback; keep the project and media in your project folder.

## Common mistakes

- **Wrong timeline frame rate or resolution** set after editing has started.
- **Shots held too long** because they were expensive to generate.
- **Transitions on every cut.**
- **Text in unsafe areas** hidden by platform interface elements.

## Try it

Edit a polished 30-second social video from your generated clips: cut it to a music track with beat markers, include at least one speed ramp and one J- or L-cut, and add a title within the safe area.

Possible answer: 9:16 timeline at 30 fps; music in, markers on beats; hook shot first (orbit around the product), cuts every 1–2 beats during the build, a slow-motion speed ramp on the hero shot, the voice line starting under the previous shot (J-cut), end title centred above the bottom 20% of the frame.

## Summary

- Set the timeline resolution and frame rate first; organise media in bins.
- Edit in stages: assembly, rough cut, fine cut, picture lock.
- Pace with music and varied shot lengths; cut on action; use few transitions and safe-area titles.

## Key terms

- **Timeline:** Where clips are arranged in time.
- **Picture lock:** The point when edit timing is final.
- **J-cut / L-cut:** Audio starting before / continuing after the picture cut.
- **Speed ramp:** Gradual speed change within a clip.
- **Safe area:** Part of the frame not covered by interface elements.
