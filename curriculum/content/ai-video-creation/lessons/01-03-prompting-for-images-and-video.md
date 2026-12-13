---
title: Prompting for images and video
module: 1
position: 3
minutes: 30
objectives:
  - Write structured prompts with subject, action, camera and style
  - Iterate on prompts systematically
  - Keep a prompt library
skills: [ai-video-generation]
sources:
  - title: "Google Cloud: Veo prompt guide"
    url: https://docs.cloud.google.com/gemini/platform/models/video/video-gen-prompt-guide
  - title: "Google Flow Help"
    url: https://support.google.com/flow/
  - title: "Google DeepMind: Veo"
    url: https://deepmind.google/models/veo/
---

## Why this matters

The prompt is your direction to the "camera crew". Vague prompts give generic, random results and waste credits; structured prompts give control and repeatability. The same structure works, with small changes, across Flow, Kling, Runway, Higgsfield and ComfyUI.

## A structured prompt

Cover these elements, roughly in this order (put the most important first):

| Element | Question | Example |
| --- | --- | --- |
| **Subject** | Who or what? | a young female courier in a yellow raincoat |
| **Action** | What happens? | rides a scooter through traffic, glancing at her phone |
| **Environment** | Where and when? | rainy neon-lit street in a futuristic city at night |
| **Camera** | Shot, angle, movement, lens | medium tracking shot from the side, 35mm |
| **Lighting** | Light quality and direction | reflections of pink and blue neon, wet asphalt |
| **Style** | Look and genre | photorealistic, cinematic, anamorphic film look |
| **Motion** | Speed and physics | steady speed, rain drops streaking, natural motion |
| **Composition** | Framing | subject on the left third, city depth behind |
| **Audio** (if supported) | Sound and dialogue | rain, distant traffic, she says: "Almost there." |
| **Format** | Aspect ratio, duration | 16:9, 8 seconds |

Written as one prompt:

```text
Medium tracking shot from the side, 35mm lens: a young female courier in a yellow
raincoat rides a scooter through a rainy neon-lit street of a futuristic city at night,
glancing at her phone. Pink and blue neon reflects on wet asphalt, rain streaks past
the camera. Photorealistic cinematic film look, shallow depth of field, subject on the
left third. Natural, steady motion. Audio: heavy rain, distant traffic.
```

Tips:

- **One main action per clip**: 5–10 second clips can't contain a whole story.
- **Concrete, visual words** beat abstract ones: "tears on her cheek, trembling lips" rather than "sad".
- **Describe what you want**, not what you don't (many tools ignore "no ..."); use a negative prompt field where the tool has one.
- **Dialogue**: put spoken words in quotes and say who speaks; keep lines short.
- **Text in images** (logos, signs) is often unreliable; add text in editing instead.

## Iterating systematically

Change **one thing at a time** and record what happened, like an experiment:

1. Generate a baseline (often as an image).
2. Adjust one element: lens, light, camera move, wording of the action.
3. Compare and keep the better version.
4. When the frame is right, animate it (image-to-video, next module).

Use **seeds** where the tool exposes them: the same seed and prompt give similar results, so you can test one change fairly.

## A prompt library

Save prompts that work, with the tool, model, settings, seed and a thumbnail. A spreadsheet, Notion page or a small script works. Here's a tiny prompt builder in Python that keeps prompts consistent across shots:

```python
style = "photorealistic cinematic film look, anamorphic lens flares, teal and orange grade"
character = "a young female courier in a yellow raincoat and black helmet"

shots = [
    {"camera": "extreme wide establishing shot, drone descending",
     "action": "a futuristic city glowing in heavy rain at night"},
    {"camera": "medium tracking shot from the side, 35mm",
     "action": f"{character} rides a scooter through traffic"},
    {"camera": "close-up, 85mm, shallow depth of field",
     "action": f"{character} looks up as the rain stops, a faint smile"},
]

for n, shot in enumerate(shots, 1):
    prompt = f"{shot['camera'].capitalize()}: {shot['action']}. {style.capitalize()}. 16:9."
    print(f"Shot {n}: {prompt}\n")
```

```text
Shot 1: Extreme wide establishing shot, drone descending: a futuristic city glowing in heavy rain at night. Photorealistic cinematic film look, anamorphic lens flares, teal and orange grade. 16:9.

Shot 2: Medium tracking shot from the side, 35mm: a young female courier in a yellow raincoat and black helmet rides a scooter through traffic. Photorealistic cinematic film look, anamorphic lens flares, teal and orange grade. 16:9.

Shot 3: Close-up, 85mm, shallow depth of field: a young female courier in a yellow raincoat and black helmet looks up as the rain stops, a faint smile. Photorealistic cinematic film look, anamorphic lens flares, teal and orange grade. 16:9.
```

Reusing the same `style` and `character` text in every shot is the simplest way to improve consistency.

## Common mistakes

- **Prompt soup**: long lists of keywords ("8k, masterpiece, ultra detailed...") that add little.
- **Too many actions** in one clip.
- **Changing everything between attempts**, so you can't tell what helped.
- **Not saving successful prompts and settings.**

## Try it

Write prompts for three shots of a perfume advert (product reveal, model close-up, final logo shot) using the table above. Then plan two variations of the first prompt that each change a single element.

Possible answer: Shot 1: "Extreme close-up macro shot, slow orbit: a black glass perfume bottle with gold cap on a wet black marble surface, droplets on the glass, single hard rim light from behind, dark luxurious background, photorealistic commercial look, 9:16." Variations: (a) change only the lighting to "soft golden backlight with gentle haze"; (b) change only the camera to "slow dolly in from above".

## Summary

- Structure prompts: subject, action, environment, camera, lighting, style, motion, composition, audio, format.
- Use concrete visual language and one main action per clip; add text and logos in editing.
- Iterate one change at a time, use seeds, and keep a prompt library.

## Key terms

- **Prompt:** Text instructions for a generator.
- **Negative prompt:** What to avoid, where supported.
- **Seed:** Number controlling the random starting point of a generation.
- **Iteration:** Repeating with small, deliberate changes.
- **Prompt library:** Saved prompts with settings and results.
