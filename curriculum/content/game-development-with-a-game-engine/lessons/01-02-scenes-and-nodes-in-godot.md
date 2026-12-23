---
title: Scenes and nodes in Godot
module: 1
position: 2
minutes: 30
objectives:
  - Navigate the Godot editor
  - Build scenes from nodes
  - Organise a project
skills: [game-engine-scripting]
sources:
  - title: "Godot docs: nodes and scenes"
    url: https://docs.godotengine.org/en/stable/getting_started/step_by_step/nodes_and_scenes.html
  - title: "Godot docs: project organisation"
    url: https://docs.godotengine.org/en/stable/tutorials/best_practices/project_organization.html
---

## Why this matters

Everything in a Godot game, the player, an enemy, a coin, a menu, a whole level, is built from **nodes** arranged in **scenes**. Once this model clicks, the rest of Godot is learning which nodes exist. Good scene structure also keeps projects manageable as they grow.

## The editor

Download Godot 4 from godotengine.org (a single executable, no installer needed), create a project, and you'll see:

- **Scene dock** (top left): the node tree of the open scene.
- **FileSystem dock** (bottom left): project files (`res://` is the project root).
- **Viewport** (centre): 2D, 3D, Script and AssetLib workspaces.
- **Inspector** (right): properties of the selected node.
- **Output and debugger** (bottom): logs, errors, the profiler.

Press **F5** to run the main scene, **F6** to run the current scene.

## Nodes

A **node** is an object with a name, properties, a script (optional) and children. Each node type does one job:

| Node | Purpose |
|---|---|
| `Node2D` | Base for anything with a 2D position, rotation and scale |
| `Sprite2D` | Draws a texture |
| `AnimatedSprite2D` | Plays frame animations |
| `CharacterBody2D` | A body you move with code (players, enemies) |
| `CollisionShape2D` | Gives a body or area its shape |
| `Area2D` | Detects overlaps (pickups, triggers, hitboxes) |
| `Camera2D` | Controls the view |
| `Timer` | Fires after a delay |
| `AudioStreamPlayer2D` | Plays positional sound |
| `Control` nodes (`Label`, `Button`, containers) | User interface |

Children inherit their parent's **transform**: move the player and its sprite, collision shape and camera move with it.

## Scenes

A **scene** is a saved tree of nodes (`.tscn` file). Scenes can contain other scenes as **instances**, so you build a `Coin` scene once and place it many times, or build a `Player` scene and drop it into every level. A typical player scene:

```text
Player (CharacterBody2D)        <- root node, with player.gd attached
├── Sprite2D                    <- the picture
├── CollisionShape2D            <- a capsule shape
├── AnimationPlayer             <- animations
├── Camera2D                    <- follows the player
└── HurtBox (Area2D)
    └── CollisionShape2D
```

And a level:

```text
Level1 (Node2D)
├── TileMapLayer               <- ground and walls
├── Player (instance of player.tscn)
├── Coins (Node2D)
│   ├── Coin (instance of coin.tscn)
│   └── Coin (instance of coin.tscn)
├── Enemies (Node2D)
└── HUD (instance of hud.tscn, a CanvasLayer)
```

Think of scenes as reusable **components**: each should work on its own (you can run it with F6) and communicate with others through **signals** (lesson 3.2) rather than reaching deep into other scenes.

## Organising a project

Group files by feature, not by type:

```text
res://
├── player/       player.tscn, player.gd, player.png, jump.wav
├── enemies/slime/
├── levels/       level_1.tscn, level_2.tscn
├── ui/           hud.tscn, main_menu.tscn
├── autoload/     game_state.gd
└── assets/fonts/
```

Use `snake_case` for files and folders, `PascalCase` for node names, and commit the project to Git (Godot's text-based `.tscn` files diff reasonably well; ignore the `.godot/` cache folder).

## Common mistakes

- **One giant scene** with everything inside.
- **Scaling collision shapes** with the node's scale instead of editing the shape (physics behaves oddly).
- **Deep node paths** like `get_node("../../Level/Enemies/Boss")`, which break when the tree changes.
- **Not using scene instancing** and copying nodes by hand.
- **No version control.**

## Try it

Sketch the node tree for a `Coin` scene that spins, plays a sound and disappears when the player touches it.

Possible answer: `Coin (Area2D)` with children `AnimatedSprite2D` (spin animation), `CollisionShape2D` (circle), and `AudioStreamPlayer2D` (pickup sound), plus a script that connects `body_entered`, plays the sound, hides the sprite and calls `queue_free()` after the sound finishes.

## Summary

- Godot games are trees of nodes; each node type does one job, and children follow their parent's transform.
- Scenes are saved node trees that can be instanced inside other scenes as reusable components.
- Organise files by feature, keep scenes self-contained, and use version control.

## Key terms

- **Node:** The basic building block in Godot.
- **Scene:** A saved tree of nodes.
- **Instance:** A copy of a scene placed in another scene.
- **Inspector:** The panel for editing node properties.
- **res://:** The root path of a Godot project.
