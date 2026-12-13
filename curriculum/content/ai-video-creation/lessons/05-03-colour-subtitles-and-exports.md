---
title: Colour, subtitles and exports
module: 5
position: 3
minutes: 30
objectives:
  - Match and grade shots for a consistent look
  - Add readable subtitles
  - Export for YouTube, Shorts, Reels and TikTok
skills: [video-post-production]
sources:
  - title: "Blackmagic Design: DaVinci Resolve training"
    url: https://www.blackmagicdesign.com/products/davinciresolve/training
  - title: "YouTube Help: Recommended upload encoding settings"
    url: https://support.google.com/youtube/answer/1722171
  - title: "W3C: Making audio and video media accessible (captions)"
    url: https://www.w3.org/WAI/media/av/captions/
---

## Why this matters

Clips from different generations rarely match: one is warmer, another darker, a third more saturated. Colour grading makes them one film and sets the mood. Subtitles make videos accessible and watchable without sound. And correct exports make sure all your work looks sharp on each platform instead of being crushed by recompression.

## Colour: correct, then grade

In Resolve's **Color** page, work in two steps per shot:

1. **Correction** (make shots neutral and matching): exposure (lift/gamma/gain or primaries wheels), white balance (remove unwanted colour casts), contrast and saturation. Use **scopes** (waveform for brightness, vectorscope for colour) rather than your eyes alone; skin tones should sit near the vectorscope's skin-tone line.
2. **Grading** (create the look): apply a creative style across all shots, for example warm highlights and teal shadows, low saturation for drama, soft contrast for a dreamy look. Use **shared nodes / groups** or a saved grade (a still or LUT) so every shot gets the same look.

Useful tools: **shot match** to bring one clip towards a reference, **qualifiers** and **power windows** to adjust only skin or the sky, film grain and halation to blend AI footage. Keep looks subtle; extreme grades emphasise artefacts.

## Subtitles and captions

- **Captions** for accessibility include speech and important sounds; **subtitles** translate speech; **open captions** are burned in, **closed captions** can be switched on and off.
- Resolve can **transcribe and create subtitles** from audio (check accuracy and edit), or import/export **SRT** files.
- Readability: 1–2 lines, about 32–42 characters per line, at least about 1 second on screen and time to read, high contrast (white text with a shadow or box), consistent position.
- Social formats: many creators burn in **large, punchy captions** in the centre-lower third (inside the safe area); for YouTube, upload an SRT as closed captions too (searchable and accessible).

```text
1
00:00:00,500 --> 00:00:02,800
The storm came faster than he expected.

2
00:00:03,000 --> 00:00:05,200
[generator sputters and dies]
```

## Exports

Use the **Deliver** page (or render presets) and export a high-quality **master** first, then platform versions:

| Platform | Resolution | Aspect | Notes |
| --- | --- | --- | --- |
| YouTube | 1920×1080 (or 3840×2160) | 16:9 | H.264 high bitrate, or upload higher quality for better processing |
| YouTube Shorts | 1080×1920 | 9:16 | Up to 3 minutes |
| Instagram Reels | 1080×1920 | 9:16 | Keep text away from bottom and edges |
| TikTok | 1080×1920 | 9:16 | Same safe-area care |
| Feeds | 1080×1350 | 4:5 | Optional for Instagram/LinkedIn posts |

Settings: H.264 (or H.265) MP4, frame rate same as the timeline, a generous bitrate (for 1080p, roughly 10–20 Mbit/s or more), AAC audio 48 kHz around 320 kbit/s. Watch the export once fully before publishing.

**Reframing for 9:16**: don't just crop the centre: reposition each shot to keep the subject visible, use the blurred-background fill when needed, and enlarge text. Better still, compose key shots for both formats from the start.

## Common mistakes

- **Grading before correcting**, so shots still don't match.
- **Judging colour only by eye** on an uncalibrated screen.
- **Tiny or fast subtitles.**
- **Low bitrate exports** that platforms compress further.

## Try it

Take your 30-second edit, correct and grade all shots to one look using scopes, create subtitles (SRT) for all speech, and export a 16:9 master, a 9:16 version and an SRT file.

Possible answer: corrected each shot's white balance and exposure using the waveform; applied a shared grade (slight teal shadows, warm highlights, −10% saturation, fine grain); auto-transcribed and fixed subtitles to two short lines; exported H.264 1920×1080 at 16 Mbit/s and a reframed 1080×1920 version with burned-in captions, plus an SRT for YouTube.

## Summary

- Correct (neutral and matching) before grading (creative look); use scopes and shared grades.
- Create readable captions/subtitles; burn in for social, upload SRT for YouTube.
- Export a high-quality master and per-platform versions with correct resolution, aspect and bitrate; reframe carefully for 9:16.

## Key terms

- **Colour correction:** Making shots neutral and consistent.
- **Colour grading:** Creating a stylistic look.
- **Scopes:** Graphs measuring brightness and colour.
- **SRT:** A common subtitle file format.
- **Bitrate:** Amount of data per second in a video file.
