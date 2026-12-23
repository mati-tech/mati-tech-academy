---
title: A responsive platformer controller
kind: homework
submit: [link, text]
points: 20
minutes: 240
---

## Task

In Godot 4, build a platformer test scene with floors, platforms, gaps and walls (shapes or a TileMapLayer), and a player `CharacterBody2D` with:

1. Input map actions for move, jump and dash with keyboard and gamepad bindings.
2. Acceleration and friction on the ground and lower control in the air.
3. Gravity, variable jump height, coyote time and jump buffering, all exposed with `@export` for tuning.
4. A dash with cooldown, and simple animations (idle, run, jump, fall).
5. A short video or GIF comparing the controller with and without coyote time and buffering.

## What to hand in

A link to the project (Git repository or archive) and a text answer with your tuned values, why you chose them, and the video link.

## How it's graded

| Criterion | Points |
| --- | --- |
| Input map with keyboard and gamepad | 3 |
| Movement with acceleration and friction | 4 |
| Jumping with variable height, coyote time and buffer | 7 |
| Dash and animations | 4 |
| Comparison and explanation | 2 |
