---
title: How games are made
module: 1
position: 1
minutes: 25
preview: true
objectives:
  - Describe what a game engine does
  - Explain roles and the production pipeline
  - Compare Godot, Unity and Unreal
skills: [game-design-production]
sources:
  - title: "Godot Engine: introduction"
    url: https://docs.godotengine.org/en/stable/about/introduction.html
  - title: "Game Programming Patterns: introduction"
    url: https://gameprogrammingpatterns.com/introduction.html
---

## Why this matters

Games are among the most complex software people build: real-time graphics, physics, audio, input, AI, networking, all running 60 times a second, and they have to be fun. Engines handle most of the hard infrastructure so small teams, even single developers, can ship games. This course uses **Godot 4**, a free, open-source engine that's light enough for any computer and popular with indie developers.

## What a game engine provides

| System | What it does |
|---|---|
| **Rendering** | Draws 2D sprites or 3D models, lights, shaders and particles |
| **Scene system** | Organises game objects in a hierarchy and manages their lifecycle |
| **Scripting** | Runs your game logic (GDScript or C# in Godot; C# in Unity; C++ and Blueprints in Unreal) |
| **Physics** | Collisions, gravity, rigid bodies |
| **Input** | Keyboard, mouse, gamepad, touch, mapped to actions |
| **Audio** | Sound effects, music, mixing |
| **Animation** | Sprite frames, property tweens, skeletal animation |
| **UI** | Menus, HUDs, layouts |
| **Tools** | Editor, debugger, profiler, export to many platforms |

Without an engine you'd write all of this yourself, which some developers do (with libraries such as SDL, raylib or pygame), but it takes far longer.

## Engines compared

| Engine | Strengths | Consider |
|---|---|---|
| **Godot** | Free and open-source (MIT), tiny download, excellent 2D, GDScript is easy, exports to desktop, web and mobile | Smaller asset store; 3D improving but behind Unreal for high-end graphics |
| **Unity** | Huge ecosystem and job market, strong mobile and VR | Commercial licence terms; heavier editor |
| **Unreal** | Top-quality 3D graphics, used for AAA games | Heavy, C++ is harder; royalties above a revenue threshold |
| **Others** | Defold, GameMaker, Bevy (Rust), raylib | Niches and personal preference |

Concepts in this course (game loop, vectors, physics, state machines, pathfinding, design) transfer to any engine.

## Roles and the pipeline

Small studios combine roles; large ones have specialists: **game designers** (rules, levels, balance), **programmers** (gameplay, engine, tools, network), **artists** (2D, 3D, animation, VFX, UI), **sound designers and composers**, **producers**, **QA testers**, and **community and marketing**.

A typical pipeline:

1. **Concept**: idea, target audience, core mechanic.
2. **Prototype**: test whether the core mechanic is fun, with placeholder art, in days.
3. **Pre-production**: design document, art style, technical plan, vertical slice (one polished level).
4. **Production**: build content and features.
5. **Polish and testing**: game feel, bugs, balance, performance.
6. **Release** and **live operations**: updates, patches, community.

The biggest risk for beginners is **scope**: start with very small games, finish them, and grow.

## Common mistakes

- **Starting with a dream MMO or open world.**
- **Polishing art before the mechanic is fun.**
- **Choosing an engine by hype** rather than the game's needs.
- **Never finishing**: an unfinished game teaches less than a finished small one.

## Try it

Pick a simple game you like (for example *Flappy Bird* or *Snake*). List its core mechanic, which engine systems it uses, and what a one-day prototype would include.

Possible answer: *Snake*: the core mechanic is steering a growing line on a grid without hitting yourself. Systems: input, a timer-based game loop, simple rendering, collision checks on the grid, UI for the score, audio for eating. A one-day prototype: grid movement, food spawning, growth, game over and restart, with coloured squares as art.

## Summary

- Engines provide rendering, scenes, scripting, physics, input, audio, animation, UI and tools.
- Godot is free, open-source and strong in 2D; the concepts transfer to Unity, Unreal and others.
- Games move from concept and prototype through production and polish to release; keep scope small and finish.

## Key terms

- **Game engine:** Software providing the core systems for making games.
- **Prototype:** A quick, rough version that tests an idea.
- **Vertical slice:** One small, fully polished part of a game.
- **Core mechanic:** The main action the player repeats.
- **Scope:** How much a game tries to include.
