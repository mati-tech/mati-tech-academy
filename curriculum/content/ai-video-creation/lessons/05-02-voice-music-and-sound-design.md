---
title: Voice, music and sound design
module: 5
position: 2
minutes: 30
objectives:
  - Create voiceovers and character voices
  - Layer dialogue, music, ambience and effects
  - Use licensed music and sound safely
skills: [video-post-production]
sources:
  - title: "YouTube Help: YouTube Audio Library"
    url: https://support.google.com/youtube/answer/3376882
  - title: "ElevenLabs documentation"
    url: https://elevenlabs.io/docs
  - title: "Audacity manual"
    url: https://manual.audacityteam.org/
---

## Why this matters

Viewers forgive imperfect pictures far more than bad sound. Clear voice, fitting music and rich ambience make AI footage feel real and emotional; silence or a noisy, unbalanced mix makes it feel cheap. On social platforms many people watch without sound, so captions matter too (next lesson), but for those who listen, sound carries half the experience.

## The layers of a soundtrack

| Layer | Purpose | Sources |
| --- | --- | --- |
| **Dialogue / voiceover** | Story and information | Your own recording, text-to-speech, model-generated dialogue |
| **Music** | Emotion, pace | Licensed libraries, generated music |
| **Ambience (room tone, atmosphere)** | Place and continuity | Libraries, field recordings, generated audio |
| **Sound effects (SFX)** | Actions and impact | Libraries, Foley you record, generated SFX |

## Voiceovers

- **Write for the ear**: short sentences, natural words, read aloud to check timing (about 130–160 words per minute; a 30-second ad holds roughly 65–80 words).
- **Record yourself** with a decent USB or phone mic in a quiet, soft room (curtains and clothes reduce echo); speak 15–20 cm from the mic.
- **Text-to-speech tools** (for example ElevenLabs) produce natural narration and character voices in many languages: choose a voice that fits the character, adjust stability and style, and use punctuation and line breaks to control pauses. Generate several takes and pick the best.
- **Voice cloning** only of your own voice, or with written permission from the speaker. Cloning someone without consent can be illegal and violates platform rules.
- Many video models now generate dialogue with lip-sync directly; you can still replace or clean that audio in post.

## Music and licensing

Only use music you have rights for:

- **YouTube Audio Library** (free; some tracks require attribution; licence terms apply mainly to YouTube use).
- **Royalty-free/subscription libraries** (Artlist, Epidemic Sound, Pixabay Music, Uppbeat free tier): check whether the licence covers client work and paid ads.
- **AI-generated music**: check the tool's terms for commercial use and ownership; YouTube requires disclosure of realistic synthetic content, including AI music that is the main focus of a video.
- Never use commercial songs without a licence: videos get muted, blocked or claimed.

Choose music for **emotion and tempo**, then edit pictures to it (lesson 5.1). Edit music length with cuts on phrase boundaries or by building from stems.

## Mixing basics

Mix in Resolve's **Fairlight** page or **Audacity**:

1. **Clean** voice: noise reduction, voice isolation, remove clicks; EQ (cut rumble below ~80 Hz, reduce harshness); compressor for even level.
2. **Levels**: dialogue is king. Typical target: dialogue around −12 to −6 dBFS peaks; music sits well below under speech; **ducking** lowers music automatically when the voice speaks.
3. **Ambience** under every scene, continuing across cuts, hides that clips were generated separately.
4. **SFX** for key actions (footsteps, door, whoosh on transitions) sell realism.
5. **Loudness for delivery**: streaming platforms normalise to around −14 LUFS integrated; mix to roughly that level and keep true peaks below −1 dBTP. Resolve's loudness meter shows it.
6. Check on headphones **and** phone speakers.

## Common mistakes

- **Music drowning the voice.**
- **Unlicensed music** in published or client videos.
- **No ambience**, so scenes feel empty and cuts feel abrupt.
- **Cloning voices without consent.**

## Try it

Make a one-minute narrated film: write a narration script of 130–150 words, produce the voice (recorded or synthetic), add licensed music, continuous ambience and at least five sound effects, and mix to about −14 LUFS.

Possible answer: e.g. narration for the lighthouse story recorded on a phone in a wardrobe-quiet room, cleaned with voice isolation; YouTube Audio Library ambient track ducked under the voice; storm and rain ambience throughout; SFX: thunder, generator cough, footsteps on metal stairs, match strike, ship horn; loudness meter shows −14 LUFS integrated, −1.5 dBTP.

## Summary

- Build soundtracks in layers: voice, music, ambience and effects.
- Write narration for the ear, record cleanly or use TTS; clone voices only with consent.
- Use licensed music, clean and balance audio, duck music under voice, and deliver around −14 LUFS.

## Key terms

- **Voiceover:** Narration recorded separately from the pictures.
- **Ambience:** Background sound of a place.
- **Ducking:** Automatically lowering music under speech.
- **LUFS:** Loudness unit used by streaming platforms.
- **Foley:** Recorded everyday sound effects.
