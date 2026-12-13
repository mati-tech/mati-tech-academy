---
title: What AI video creators do
module: 1
position: 1
minutes: 25
preview: true
objectives:
  - Describe the AI video production pipeline from idea to publishing
  - Compare the main generation tools and what each is good at
  - Plan a zero-budget cloud-first setup
skills: [ai-video-generation, video-storytelling]
sources:
  - title: "Google Flow Help: Manage your Google Flow credits"
    url: https://support.google.com/flow/answer/16526234
  - title: "Comfy Cloud: free tier announcement"
    url: https://blog.comfy.org/p/free-tier-arrives-in-comfy-cloud
  - title: "DaVinci Resolve"
    url: https://www.blackmagicdesign.com/products/davinciresolve
---

## Why this matters

Generative AI lets one person make footage that used to need a camera crew, actors and locations: cinematic scenes, product adverts, characters, social media series. But the people who succeed aren't the ones who know the newest model; they're the ones who can tell a story, direct a shot and finish a video properly. This course teaches both: the AI tools and the filmmaking skills that make the results worth watching.

## The production pipeline

AI video follows the same stages as traditional filmmaking, with generation replacing filming:

| Stage | What you do | Typical tools |
| --- | --- | --- |
| **Development** | Idea, audience, goal, script | Notes, an LLM for brainstorming |
| **Pre-production** | Storyboard, shot list, character and style references | Image generators, documents, spreadsheets |
| **Generation** ("production") | Generate keyframes and video clips, many takes per shot | Google Flow (Veo), Kling, Higgsfield, Runway, ComfyUI |
| **Post-production** | Edit, sound, voice, music, colour, subtitles | DaVinci Resolve, Audacity, voice tools |
| **Delivery** | Export 16:9 and 9:16, thumbnails, descriptions, disclosure | YouTube, Instagram, TikTok |

Expect a **low hit rate**: you may generate five to ten takes to get one usable shot. Good planning reduces waste.

## The tool landscape

Tools change every few months, so learn the categories and the skills behind them:

- **All-in-one video generators** (cloud): Google **Flow** with Veo models, **Kling**, **Runway**, **Higgsfield** (camera moves and presets), Seedance, PixVerse. Strengths differ: realism, motion, camera control, character consistency, sound.
- **Image generators** for keyframes and references: built into most of the above, plus Krea and others.
- **Node-based workflows**: **ComfyUI** (local or Comfy Cloud) for full control, repeatable pipelines and open models.
- **Audio**: text-to-speech and voice tools (for example ElevenLabs), music libraries, Audacity for editing.
- **Editing and finishing**: **DaVinci Resolve** (free version is very capable), CapCut for quick social edits.

## A zero-budget, cloud-first setup

You don't need an expensive graphics card. Generation runs on the providers' servers; your computer handles writing, planning, editing and publishing.

- **Free allowances** exist but are limited and change often. As of December 2026, Google documents **50 Flow credits per day** for non-subscribers (a 720p Veo 3.1 Lite clip of 4–8 seconds costs 10 credits), with video generation possibly unavailable to free users during peak hours. Comfy Cloud has announced a monthly free credit allowance. Always check the current limits in your account before planning a project.
- Plan generations carefully: test prompts on **images first** (cheap), then animate only the best frames.
- DaVinci Resolve's free version runs on most modern PCs; use **proxy media** or lower playback resolution on weak machines.
- Organise files from day one: `project/01_script`, `02_refs`, `03_generations/shot-04/take-03.mp4`, `04_audio`, `05_edit`, `06_exports`.

## Skills that outlast the tools

Storytelling, camera language, composition, editing rhythm and sound matter more than any model. A well-planned 30-second advert beats 100 random clips. This course spends as much time on these as on the generators.

## Common mistakes

- **Chasing every new model** instead of finishing projects.
- **Generating without a plan**, burning credits on unusable shots.
- **Buying hardware first.**
- **Ignoring rights and disclosure** (module 6) when publishing or working for clients.

## Try it

Write a one-page plan for your first project: a 20–30-second cinematic montage. Include the idea in one sentence, the audience, five shots, the tools you'll use (with their current free limits, checked today), and a folder structure.

Possible answer: "A rainy night in a neon city, seen through a lonely delivery rider" for social media viewers; shots: establishing wide of the city, close-up of rain on a helmet, tracking shot of the scooter, over-the-shoulder at a door, final wide as the rider leaves; tools: Flow for generation (50 daily credits), DaVinci Resolve for editing, free music from the YouTube Audio Library; folders as above.

## Summary

- AI video follows the film pipeline: development, pre-production, generation, post-production, delivery.
- Learn tool categories; individual tools and free limits change frequently.
- Work cloud-first, test with images before video, organise files, and invest in storytelling and editing skills.

## Key terms

- **Generation:** Creating images or video clips with an AI model.
- **Take:** One generated attempt at a shot.
- **Keyframe:** A still image used as the starting point of a clip.
- **Credits:** Units that cloud tools charge per generation.
- **Proxy media:** Lightweight copies of footage for smooth editing.
