---
title: Characters and consistency
module: 2
position: 3
minutes: 30
objectives:
  - Design a reusable character with reference images
  - Keep faces, clothing and locations consistent
  - Animate characters, dialogue and lip-sync
skills: [ai-video-generation, video-storytelling]
sources:
  - title: "Kling AI"
    url: https://kling.ai/
  - title: "Google Flow Help"
    url: https://support.google.com/flow/
  - title: "YouTube Help: Disclosing altered or synthetic content"
    url: https://support.google.com/youtube/answer/14328491
---

## Why this matters

Audiences follow characters. A film, a series or an influencer account falls apart if the face, hair or clothes change from shot to shot. Character consistency is one of the hardest problems in AI video, and solving it is what separates a montage from a story.

## Design the character first

Write a **character sheet** and generate a **reference set** before any scene:

- **Identity**: name, age range, role, personality in three words.
- **Fixed visual traits**: face shape, hair (colour, length, style), skin tone, distinguishing marks, body type, signature clothing and colours, accessories.
- **Reference images**: front, three-quarter and profile portraits on a neutral background; full-body shot; a few expressions (neutral, smiling, angry, surprised).

Pick the best images and keep them in `02_refs/character-name/`. Create **original** characters: never base them on a real person's face without written consent.

## Consistency techniques

1. **Reference inputs**: most tools let you upload character images ("ingredients", elements, character or subject references). Use the same set for every shot.
2. **Identical description text**: paste the same character block into every prompt.
3. **Image-to-video** from keyframes that already contain the right character.
4. **Wardrobe and location sheets**: also fix costumes, props and places with references.
5. **Training a LoRA** (lesson 4.2) in ComfyUI for maximum consistency across many shots.
6. **Edit around problems**: cut before a face drifts; use wider or back-facing shots where consistency is weaker.

## Animating characters

- **Expressions and gestures**: describe them precisely ("raises an eyebrow, half smile").
- **Reference-driven motion**: some tools (for example Kling's motion control) transfer movement from a reference video onto your character, giving natural gestures and dance or sports moves.
- **Dialogue**: many current models generate speech with matching lip movement from a quoted line; alternatively generate the voice separately (lesson 5.2) and apply a **lip-sync** tool to the clip.
- **Talking heads** (presenters, UGC): keep the camera static, framing medium close-up, lines short (one or two sentences per clip), and cut between angles.

## Character realism and ethics

Fictional characters, including virtual influencers, are legitimate creative work when audiences aren't deceived: disclose realistic AI-generated people (platform rules and, in the EU, the AI Act's transparency obligations from August 2026), don't use real people's likeness or voice without consent, and don't make a character appear to be a real customer giving a genuine testimonial.

## Common mistakes

- **Starting scenes before the character is defined.**
- **Slightly different descriptions** in each prompt.
- **Long dialogue in one clip**, which breaks lip-sync.
- **Look-alikes of celebrities or real people.**

## Try it

Create a character sheet and reference set for an original character, then plan a 30-second introduction in three environments (home, street, workplace) with one line of dialogue.

Possible answer: "Leila, 28, bicycle mechanic, curious, stubborn and warm; short curly black hair, small scar on left eyebrow, green overalls with rolled sleeves, red bandana, silver ring." References: front, three-quarter, profile, full body, four expressions. Shots: wide of her workshop at dawn, medium close-up fixing a wheel, tracking shot cycling through a market, close-up at the end: "Anything with wheels, I can fix."

## Summary

- Define a character sheet and reference set before generating scenes.
- Use references, identical descriptions, image-to-video, wardrobe/location sheets and LoRAs for consistency.
- Animate with precise expressions, motion references and short dialogue; disclose realistic synthetic people and respect likeness rights.

## Key terms

- **Character sheet:** The fixed description of a character.
- **Reference image:** An input that guides how a subject looks.
- **Lip-sync:** Matching mouth movement to speech.
- **Motion control:** Transferring movement from a reference video.
- **Virtual influencer:** A fictional online persona.
