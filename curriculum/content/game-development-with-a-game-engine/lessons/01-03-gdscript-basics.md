---
title: GDScript basics
module: 1
position: 3
minutes: 30
objectives:
  - Write GDScript with variables, functions and types
  - Use lifecycle callbacks such as _ready and _process
  - Export variables to the editor
skills: [game-engine-scripting]
sources:
  - title: "Godot docs: GDScript reference"
    url: https://docs.godotengine.org/en/stable/tutorials/scripting/gdscript/gdscript_basics.html
  - title: "Godot docs: GDScript style guide"
    url: https://docs.godotengine.org/en/stable/tutorials/scripting/gdscript/gdscript_styleguide.html
---

## Why this matters

Scripts bring nodes to life: they move the player, count the score and decide when the game ends. **GDScript** is Godot's own language, designed for games and tightly integrated with the editor. If you know Python, it will feel familiar within an hour. (Godot also supports C#, and C++ through GDExtension.)

## The language at a glance

```gdscript
extends CharacterBody2D                     # this script extends a node type
class_name Player                           # optional: register a global type name

signal died                                 # a custom signal (lesson 3.2)

const MAX_HEALTH := 5                       # constant
@export var speed: float = 220.0            # shown in the Inspector, editable per instance
@export var jump_velocity := -420.0         # := infers the type
var health: int = MAX_HEALTH
var coins := 0
@onready var sprite: Sprite2D = $Sprite2D   # resolved when the node enters the tree

func _ready() -> void:                      # called once when the node and its children are ready
	print("Player ready with ", health, " health")

func _process(delta: float) -> void:        # called every frame
	sprite.flip_h = velocity.x < 0

func take_damage(amount: int) -> void:
	health = max(health - amount, 0)
	if health == 0:
		died.emit()

func add_coins(n: int = 1) -> void:
	coins += n
```

Differences from Python worth knowing:

- Indentation with **tabs** by default; `func` instead of `def`; `true`, `false`, `null`.
- **Optional static typing** (`var speed: float`, `-> void`). Use it: the editor catches more errors and typed code runs faster.
- `$NodeName` is shorthand for `get_node("NodeName")`; `%UniqueName` finds nodes marked as unique in the scene.
- Built-in types for games: `Vector2`, `Vector3`, `Color`, `Rect2`, `Transform2D`, `Array`, `Dictionary`, typed arrays such as `Array[Enemy]`.
- `match` (like `switch`), `for i in range(10)`, `for enemy in enemies`, `await` for coroutines (`await get_tree().create_timer(1.0).timeout`).

## Lifecycle callbacks

| Callback | When |
|---|---|
| `_init()` | Object created (rarely needed) |
| `_enter_tree()` | Node added to the scene tree |
| `_ready()` | Node and all children are in the tree; set up here |
| `_process(delta)` | Every rendered frame (visuals, timers, UI) |
| `_physics_process(delta)` | Every physics tick, 60 per second by default (movement, physics) |
| `_input(event)` / `_unhandled_input(event)` | An input event happened |
| `_exit_tree()` | Node removed |

Remove nodes with `queue_free()` (safely deleted at the end of the frame).

## Exported variables

`@export` variables appear in the Inspector, so designers can tune values without touching code, and each instance can differ (a fast enemy and a slow one from the same scene). Variants: `@export_range(0, 500)`, `@export_enum("Easy", "Hard")`, `@export var target: Node2D`, `@export_file("*.tscn")`.

## Debugging

`print()` and `push_warning()` write to the Output panel; breakpoints (click the line margin) pause execution; the **Remote** tab of the Scene dock shows the live node tree and values while the game runs; the debugger's **Monitors** and **Profiler** show performance.

## Common mistakes

- **Mixing tabs and spaces.**
- **Getting child nodes in `_init`** (they don't exist yet): use `_ready` or `@onready`.
- **Untyped code** that hides errors until runtime.
- **Moving physics bodies in `_process`** instead of `_physics_process`.
- **Calling `free()` instead of `queue_free()`** during gameplay.

## Try it

Write a script for a `Coin` (Area2D) with an exported `value`, which adds the value to the player and removes itself when a body named `Player` enters.

Possible answer:

```gdscript
extends Area2D

@export var value := 1

func _ready() -> void:
	body_entered.connect(_on_body_entered)

func _on_body_entered(body: Node2D) -> void:
	if body is Player:
		body.add_coins(value)
		queue_free()
```

## Summary

- GDScript is a Python-like, optionally typed language built for Godot; scripts extend node types.
- Use `_ready` for setup, `_process` for per-frame visuals and `_physics_process` for movement; free nodes with `queue_free()`.
- Export variables for tuning in the Inspector, and debug with print, breakpoints and the Remote tree.

## Key terms

- **GDScript:** Godot's built-in scripting language.
- **extends:** The node type a script builds on.
- **@export:** Makes a variable editable in the Inspector.
- **@onready:** Initialises a variable when the node is ready.
- **_physics_process:** Callback run at a fixed physics rate.
- **queue_free():** Safely deletes a node at the end of the frame.
