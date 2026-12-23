---
title: "Capstone: make and publish a complete small game"
kind: capstone
submit: [link, text]
points: 100
minutes: 2400
---

## The brief

Design, build, playtest and publish a complete small 2D game in Godot 4: for example a platformer, top-down action game, puzzle game or arcade game, with 10–30 minutes of content. Use your own or properly licensed assets. Publish it on itch.io (web build preferred) and write a postmortem.

## Requirements

**Design (15 points)**

- A design document: target feeling, core loop, mechanics, controls, difficulty curve, scope plan with milestones.

**Engineering (40 points)**

- Clean scene structure with instanced scenes, signals, groups and at most a few autoloads.
- Frame-rate-independent movement and responsive controls.
- Physics bodies, areas and planned collision layers.
- At least two enemy or obstacle behaviours using state machines, and pathfinding if the genre needs it.
- HUD, main menu, pause menu and settings; versioned saving of progress.
- Object pooling or other optimisation where needed, verified with the profiler.

**Feel and presentation (15 points)**

- Animation, sound effects, music and juice, with accessibility options (screen shake, volume, rebinding or at least clear controls).

**Testing and release (20 points)**

- Playtests with at least five people, with documented changes.
- Release builds tested on at least two platforms (for example web and Windows), published on itch.io with a good store page.

**Postmortem (10 points)**

- What went well, what went wrong, what you'd do differently, and player feedback after release.

## What to hand in

A link to the published game and to the source repository, and a text submission with the design document, playtest notes and postmortem.

## How it's graded

| Criterion | Points |
| --- | --- |
| Design | 15 |
| Engineering | 40 |
| Feel and presentation | 15 |
| Testing and release | 20 |
| Postmortem | 10 |
