---
title: Menus, settings and saves
kind: homework
submit: [link, text]
points: 15
minutes: 180
---

## Task

Turn your prototype into a complete game shell:

1. A main menu (Play, Continue, Settings, Quit) and a pause menu that work with mouse, keyboard and gamepad.
2. A settings screen with music and SFX volume (audio buses), fullscreen, and a screen-shake toggle, saved with ConfigFile.
3. A versioned JSON save of progress (unlocked levels, coins, best times) written atomically to user://, with a migration from an older format you invent.
4. Handle a damaged save file gracefully.

## What to hand in

A link to the project and a text answer describing the save format, versions and how you tested them.

## How it's graded

| Criterion | Points |
| --- | --- |
| Working menus with focus navigation | 4 |
| Settings saved and applied | 3 |
| Versioned atomic saves with migration | 6 |
| Damaged save handling | 2 |
