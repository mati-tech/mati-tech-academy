---
title: Enemies with state machines
kind: homework
submit: [link, text]
points: 20
minutes: 240
---

## Task

Add two enemy types to your game:

1. A patrolling enemy that walks between two points, chases when it sees the player (vision cone plus line-of-sight raycast), telegraphs and performs an attack, and returns to patrol after losing the player.
2. A ranged enemy that keeps its distance and shoots projectiles with a cooldown.
3. Implement both with explicit finite state machines (enum with match, or state nodes), with a single place for state changes and visible state indicators.
4. Add hurt and death states with knockback, a hit flash and a sound.
5. Draw the state diagrams.

## What to hand in

A link to the project and a text answer with the state diagrams and a short video.

## How it's graded

| Criterion | Points |
| --- | --- |
| Patrol, chase and attack with senses | 6 |
| Ranged enemy behaviour | 4 |
| Clean state machine structure | 5 |
| Hurt and death with feedback | 3 |
| State diagrams | 2 |
