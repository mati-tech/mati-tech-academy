---
title: Coins, hazards and a HUD with signals
kind: homework
submit: [link, text]
points: 15
minutes: 180
---

## Task

Extend your platformer:

1. Create reusable `Coin`, `Spike` and `Checkpoint` scenes and place many instances in a level.
2. The player emits `coins_changed`, `health_changed` and `died` signals; a HUD (CanvasLayer) and the level react without the player knowing about them.
3. A `GameState` autoload stores coins and the current checkpoint; dying respawns the player at the last checkpoint.
4. Plan and document collision layers and masks in a table.
5. A spawner that instances a falling hazard every few seconds, added to the level, not the spawner.

## What to hand in

A link to the project and a text answer with the layer table, a diagram of signal connections and a short explanation.

## How it's graded

| Criterion | Points |
| --- | --- |
| Reusable instanced scenes | 3 |
| Signal-based HUD and level reactions | 5 |
| Autoload state and checkpoints | 3 |
| Correct layers and masks with table | 2 |
| Runtime spawner | 2 |
