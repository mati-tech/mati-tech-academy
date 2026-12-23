---
title: Cameras, tilemaps and levels
module: 3
position: 3
minutes: 30
objectives:
  - Build levels with TileMap layers
  - Follow the player with a camera
  - Load and switch levels
skills: [game-engine-scripting, game-design-production]
sources:
  - title: "Godot docs: using TileMaps"
    url: https://docs.godotengine.org/en/stable/tutorials/2d/using_tilemaps.html
  - title: "Godot docs: Camera2D"
    url: https://docs.godotengine.org/en/stable/classes/class_camera2d.html
  - title: "Godot docs: change scenes manually"
    url: https://docs.godotengine.org/en/stable/tutorials/scripting/change_scenes_manually.html
---

## Why this matters

Levels are where players spend their time. Painting them from tiles is fast, keeps art consistent and gives collisions for free. A good camera keeps the action readable without making players dizzy, and clean level loading lets you build many levels without duplicating code.

## Tilemaps

A **TileSet** is a collection of tiles cut from a spritesheet (for example 16×16 or 32×32 pixels). Each tile can have **collision polygons**, **navigation polygons**, **occlusion** for 2D lights, and custom data (such as "damage: 1" for spikes). You paint tiles with `TileMapLayer` nodes (Godot 4.3+), typically one layer per purpose:

```text
Level1 (Node2D)
├── Background (TileMapLayer)   decoration, no collision
├── Ground (TileMapLayer)       walls and floors, with collision
├── Hazards (TileMapLayer)      spikes on a "hazards" physics layer
└── Foreground (TileMapLayer)   drawn over the player
```

**Terrains** (autotiling) pick the right edge and corner tiles automatically as you paint. You can also set tiles in code, which is how procedural levels work:

```gdscript
@onready var ground: TileMapLayer = $Ground
func build_floor(width: int) -> void:
	for x in width:
		ground.set_cell(Vector2i(x, 10), 0, Vector2i(1, 0))   # source id 0, atlas coordinates (1, 0)
```

Convert between world positions and cells with `local_to_map()` and `map_to_local()`.

## Cameras

A `Camera2D` as a child of the player follows it automatically. Useful properties:

- **Position smoothing** (`position_smoothing_enabled`, speed): the camera eases towards the target instead of snapping.
- **Drag margins**: the player can move within a central box before the camera follows, reducing constant motion.
- **Limits** (`limit_left`, `limit_right`…): stop the camera at level edges so players never see outside the map.
- **Look-ahead**: offset the camera in the direction of movement so players see what's coming.
- **Zoom** for different screen sizes or dramatic moments.
- **Screen shake** for impacts (lesson 4.1), by randomly offsetting `offset` and decaying it.

Smoothing is exponential easing towards the target each frame:

```python
import math
cam, target, speed = 0.0, 100.0, 5.0                 # camera x, player x, smoothing speed
for frame in range(1, 31):
    cam += (target - cam) * (1 - math.exp(-speed / 60))   # frame-rate-independent easing at 60 FPS
    if frame in (1, 5, 10, 20, 30):
        print(f"frame {frame:2}: camera at {cam:5.1f} (gap {target - cam:4.1f})")
```

```text
frame  1: camera at   8.0 (gap 92.0)
frame  5: camera at  34.1 (gap 65.9)
frame 10: camera at  56.5 (gap 43.5)
frame 20: camera at  81.1 (gap 18.9)
frame 30: camera at  91.8 (gap  8.2)
```

The camera closes most of the gap within half a second and then settles. Using `1 - exp(-speed × delta)` instead of a fixed fraction keeps the feel the same at any frame rate.

## Loading and switching levels

- Simple: `get_tree().change_scene_to_file("res://levels/level_2.tscn")` or `change_scene_to_packed(...)`.
- With a **transition**: an autoload that fades the screen out (an `AnimationPlayer` on a `ColorRect`), changes the scene, then fades in.
- **Persistent data** (score, inventory, unlocked levels) lives in an autoload or a save file (lesson 5.2), not in the level scene that gets freed.
- **Large worlds**: load chunks or rooms on demand with `ResourceLoader.load_threaded_request()` to avoid hitches.

## Level design basics

- Teach mechanics in safe situations first, then combine them and raise difficulty.
- Use landmarks and lighting to guide players.
- Keep a rhythm of tension and rest; place checkpoints before difficult sections.
- Playtest with people who haven't seen the level (lesson 5.3).

## Common mistakes

- **One giant layer** mixing decoration and collision.
- **No camera limits**, showing empty space beyond the level.
- **Instant camera snapping** or too much smoothing, making the camera lag far behind.
- **Storing progress in level scenes**, lost on scene change.
- **Huge levels loaded at once**, causing long loads.

## Try it

Plan a three-room first level that teaches jumping, then spikes, then combines both.

Possible answer: room 1 has low steps and a small gap over flat ground (failing just means walking back); room 2 introduces spikes in a pit next to a safe path so players see them before they matter; room 3 has gaps with spikes below and a checkpoint before it, with a coin trail showing the jump arc. Camera limits per room, and a door that triggers the transition to level 2.

## Summary

- Build levels with TileSets and several TileMapLayers for background, collision, hazards and foreground; terrains autotile.
- Configure cameras with smoothing, drag margins, limits and look-ahead, using frame-rate-independent easing.
- Switch levels through scene changes with transitions, keeping persistent data outside level scenes.

## Key terms

- **TileSet:** A collection of tiles with properties.
- **TileMapLayer:** A node that paints tiles on a grid.
- **Terrain (autotile):** Automatic selection of matching edge tiles.
- **Camera limits:** Boundaries the camera won't show beyond.
- **Drag margin:** Area the player can move in before the camera follows.
