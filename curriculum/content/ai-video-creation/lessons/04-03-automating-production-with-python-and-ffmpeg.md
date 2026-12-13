---
title: Automating production with Python and FFmpeg
module: 4
position: 3
minutes: 30
objectives:
  - Generate shot lists and prompts with code and LLMs
  - Assemble clips, captions and formats with FFmpeg
  - Organise projects, prompts and assets
skills: [ai-video-generation, video-post-production]
sources:
  - title: "FFmpeg documentation"
    url: https://ffmpeg.org/ffmpeg.html
  - title: "FFmpeg filters: xfade, scale, pad, drawtext"
    url: https://ffmpeg.org/ffmpeg-filters.html
  - title: "Gemini API: Generate videos with Veo"
    url: https://ai.google.dev/gemini-api/docs/video
---

## Why this matters

Once you've made a few videos by hand, you'll notice repetitive work: writing prompt variations, renaming files, assembling rough cuts, making vertical versions, adding captions. Developers can automate this, producing ten advert variations in the time one takes manually. Automation also turns your skills into a product or service.

## A simple production system

```text
script / brief ──LLM──> shot list (JSON) ──> prompts ──> generation APIs or ComfyUI
                                                              │
                              project folders + database <────┘
                                                              │
                         FFmpeg assembly ──> rough cut, 16:9 + 9:16 exports, captions
```

- **LLMs** (via API) turn a brief into a structured shot list (ask for JSON with fields such as shot, camera, action, duration, dialogue) and produce prompt variations. Always review the output.
- **Generation APIs**: Veo (Gemini API / Vertex AI), Kling, Runway and others offer paid APIs; **ComfyUI** exposes a local or cloud API to queue saved workflows with changed inputs (prompt, seed, image).
- **A database or simple JSON files** track projects, prompts, seeds, takes and approvals.
- **FFmpeg** (free command-line tool) assembles and converts video.

## FFmpeg essentials

```text
ffmpeg -i in.mp4 -ss 1.5 -t 3 -c copy part.mp4                      # trim (fast, no re-encode)
ffmpeg -f concat -safe 0 -i list.txt -c copy joined.mp4              # join clips with identical settings
ffmpeg -i in.mp4 -vf "scale=1080:-2" small.mp4                       # resize
ffmpeg -i in.mp4 -i music.mp3 -map 0:v -map 1:a -shortest out.mp4    # add music
ffmpeg -i in.mp4 -vf subtitles=captions.srt out.mp4                  # burn in subtitles
```

## A runnable example: rough cut plus vertical version

The script below creates three placeholder clips (in a real project these are your generated shots), joins them with crossfades, adds a title, and makes a 9:16 version with blurred background fill, then checks the results with ffprobe:

```python
import json, subprocess, tempfile
from pathlib import Path

def run(cmd):
    subprocess.run(cmd, check=True, capture_output=True)

work = Path(tempfile.mkdtemp())
shots = [("shot01", "testsrc2"), ("shot02", "smptebars"), ("shot03", "mandelbrot")]
for name, source in shots:                          # stand-ins for generated clips: 1920x1080, 3 s
    run(["ffmpeg", "-y", "-f", "lavfi", "-i", f"{source}=size=1920x1080:rate=24",
         "-t", "3", "-pix_fmt", "yuv420p", str(work / f"{name}.mp4")])

# Join with 0.5 s crossfades and add a title for the first 2 seconds
fade = 0.5
inputs = sum((["-i", str(work / f"{n}.mp4")] for n, _ in shots), [])
graph = (f"[0][1]xfade=transition=fade:duration={fade}:offset={3 - fade}[a];"
         f"[a][2]xfade=transition=fade:duration={fade}:offset={6 - 2 * fade}[b];"
         "[b]drawtext=text='Rough cut v1':fontsize=64:fontcolor=white:box=1:boxcolor=black@0.5:"
         "x=(w-text_w)/2:y=h-150:enable='lt(t,2)'[v]")
master = work / "roughcut_16x9.mp4"
run(["ffmpeg", "-y", *inputs, "-filter_complex", graph, "-map", "[v]", "-pix_fmt", "yuv420p", str(master)])

# Vertical 9:16: sharp video centred over a blurred, zoomed copy
vertical = work / "roughcut_9x16.mp4"
run(["ffmpeg", "-y", "-i", str(master), "-filter_complex",
     "[0]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=20[bg];"
     "[0]scale=1080:-2[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2", "-pix_fmt", "yuv420p", str(vertical)])

for f in (master, vertical):
    info = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
        "stream=width,height:format=duration", "-of", "json", str(f)], capture_output=True, text=True).stdout)
    s = info["streams"][0]
    print(f"{f.name}: {s['width']}x{s['height']}, {float(info['format']['duration']):.1f} s")
```

```text
roughcut_16x9.mp4: 1920x1080, 8.0 s
roughcut_9x16.mp4: 1080x1920, 8.0 s
```

Three 3-second clips with two half-second overlaps give 8 seconds. The same pattern scales to batches: loop over advert variations, swap music or captions, export every platform format overnight.

## Organising assets

```text
projects/2027-01-coffee-ad/
  brief.md   shotlist.json   prompts.json
  refs/  generations/shot03/take02.mp4  audio/  edit/  exports/
  workflow_comfy.json   log.csv (tool, model, seed, credits, chosen)
```

Keep generated media out of Git (large files) but keep prompts, workflows, scripts and shot lists versioned.

## Common mistakes

- **Automating before you understand the manual process.**
- **Trusting LLM shot lists blindly.**
- **Re-encoding repeatedly**, losing quality; keep high-quality masters.
- **API keys in scripts**; use environment variables.

## Try it

Write a script that reads a `shotlist.json` (shot, file, duration, caption) and builds a rough cut with captions burned in for each shot, in both 16:9 and 9:16.

Possible answer: load the JSON; for each shot trim with `-t duration`; write an SRT file whose timings are the running sum of durations; concatenate the clips (`concat` demuxer or `xfade` chain); burn subtitles with `-vf subtitles=captions.srt`; then apply the 9:16 blurred-background filter above to the result.

## Summary

- Automate repetitive steps: LLM shot lists, prompt variations, generation via APIs or ComfyUI, asset tracking.
- FFmpeg trims, joins, crossfades, titles, subtitles and converts formats; ffprobe verifies results.
- Keep prompts, workflows and scripts versioned; review AI output; store keys safely.

## Key terms

- **FFmpeg:** Command-line tool for processing video and audio.
- **Filter graph:** A chain of FFmpeg filters.
- **xfade:** FFmpeg crossfade filter.
- **ffprobe:** Tool for inspecting media files.
- **API:** Programmatic interface to a service.
