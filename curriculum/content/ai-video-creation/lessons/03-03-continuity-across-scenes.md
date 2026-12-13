---
title: Continuity across scenes
module: 3
position: 3
minutes: 30
objectives:
  - Keep lighting, props and positions consistent
  - Use scene extension and transitions
  - Select and assemble the best takes
skills: [video-storytelling, ai-video-generation]
sources:
  - title: "StudioBinder: What is continuity in film"
    url: https://www.studiobinder.com/blog/what-is-continuity-in-film/
  - title: "StudioBinder: The 180-degree rule"
    url: https://www.studiobinder.com/blog/what-is-the-180-degree-rule/
  - title: "Google Flow Help"
    url: https://support.google.com/flow/
---

## Why this matters

When a cup is full in one shot and empty in the next, or the sun is setting and then it's midday, viewers notice and stop believing the story. In AI video every shot is generated independently, so continuity doesn't happen by itself: you have to design it.

## What to keep continuous

| Element | Examples | How |
| --- | --- | --- |
| **Character** | Face, hair, costume, injuries, dirt | References, character block (lesson 2.3) |
| **Props** | Objects, their state (full/empty, open/closed) | Prop references, notes in the shot list |
| **Location** | Layout, furniture, background landmarks | Location reference images, same description |
| **Light and time** | Direction of sun, time of day, weather | Fixed lighting words, lighting reference |
| **Position and direction** | Who stands left/right, where they look and move | 180-degree rule, eyelines |
| **Sound** | Ambience continues across cuts | Add continuous ambience in editing |

## The 180-degree rule and eyelines

Imagine a line between two characters. Keep the camera on one side of it, so character A always looks right-to-left and B left-to-right. Crossing the line flips them on screen and confuses viewers. Similarly, if a character looks off-screen at something, the next shot should show it from a matching angle (an **eyeline match**). In prompts, state positions explicitly: "she stands on the left of frame facing right".

## Techniques in generation

- **Continue from the last frame**: use scene extension, or take the last frame of shot A as the first frame of shot B for a seamless continuation (export the frame from your editor).
- **Start and end frames**: generate both keyframes from the same reference set to control transitions.
- **Shared reference images** for every shot in a scene (character, location, style).
- **A continuity column** in the shot list: "cup half full", "rain started in shot 5", "bandage on right hand".

## Selecting and assembling takes

For each shot, review all takes and pick using this order:

1. **Story**: does it show what the shot needs?
2. **Continuity**: does it match the shots before and after?
3. **Artefacts**: faces, hands, physics, flicker.
4. **Performance and motion quality.**

Use only the best **part** of a take: trim to the clean seconds. Assemble a rough cut in story order first, then refine (module 5).

## Transitions

Most cuts should be simple **hard cuts**. Use transitions with purpose:

- **Match cut**: cut between two shots with similar shapes or motion (a spinning coin to a spinning planet).
- **Cut on action**: cut in the middle of a movement; the motion hides the edit.
- **J- and L-cuts**: sound of the next scene starts early or the previous sound continues (lesson 5.1).
- **Dissolve**: time passing; **fade to black**: endings.
- **Generated transitions**: start/end-frame clips morphing one scene into another can be striking, but use them rarely.

## Common mistakes

- **Mixed times of day** within a scene.
- **Characters swapping sides** between shots.
- **Fancy transitions everywhere** instead of clean cuts.
- **Using a whole take** including its flawed seconds.

## Try it

Produce a 45-second mini-story of four or five connected scenes. Keep a continuity column in your shot list, use at least one last-frame continuation and one match cut, and write down three continuity problems you fixed.

Possible answer: e.g. a paper boat's journey from a child's hands down a rainy street to a river: last frame of the gutter shot reused as first frame of the drain shot; match cut from the boat spinning in a puddle to a ferry turning on the river; fixed problems: boat colour changed (added "red paper boat" to every prompt), rain stopped between shots (added rain to style block), child's raincoat swapped sides (regenerated with explicit position).

## Summary

- Design continuity of character, props, location, light, position and sound.
- Follow the 180-degree rule and eyeline matches; state positions in prompts.
- Use last-frame continuation, start/end frames and shared references; select takes by story, continuity and quality; prefer simple cuts.

## Key terms

- **Continuity:** Consistency of details between shots.
- **180-degree rule:** Keeping the camera on one side of the action line.
- **Eyeline match:** Cutting to what a character is looking at.
- **Match cut:** A cut linking similar shapes or motion.
- **Rough cut:** The first assembly of selected shots.
