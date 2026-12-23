---
title: User interface and menus
module: 5
position: 1
minutes: 30
objectives:
  - Build HUDs and menus with Control nodes
  - Use containers and themes
  - Pause and resume the game
skills: [game-engine-scripting]
sources:
  - title: "Godot docs: user interface (UI)"
    url: https://docs.godotengine.org/en/stable/tutorials/ui/index.html
  - title: "Godot docs: pausing games"
    url: https://docs.godotengine.org/en/stable/tutorials/scripting/pausing_games.html
  - title: "Game Accessibility Guidelines"
    url: https://gameaccessibilityguidelines.com/
---

## Why this matters

Players see the UI constantly: health, score, menus, settings, dialogue. A cluttered HUD hides the action; a menu that doesn't work with a gamepad, or text too small on a phone, makes players quit. Godot's UI system (the same one the Godot editor itself is built with) handles layout across screen sizes if you use it the intended way.

## Control nodes

UI nodes inherit from `Control` and lay out in screen space:

- **Display**: `Label`, `RichTextLabel` (formatting, BBCode), `TextureRect`, `ProgressBar`, `TextureProgressBar` (health bars).
- **Input**: `Button`, `TextureButton`, `CheckBox`, `HSlider`, `OptionButton`, `LineEdit`.
- **Containers** arrange children automatically: `VBoxContainer`, `HBoxContainer`, `GridContainer`, `MarginContainer`, `CenterContainer`, `PanelContainer`, `ScrollContainer`.

Use **anchors** (presets such as "Full Rect", "Top Left", "Bottom Wide") to pin UI to screen edges, and **containers** rather than hand-placed positions so layouts adapt to different resolutions and languages.

## The HUD

Put the HUD in a `CanvasLayer` so it stays fixed on screen while the camera moves:

```text
HUD (CanvasLayer)
└── MarginContainer (anchors: Full Rect, margins 16 px)
    ├── HBoxContainer (top left)
    │   ├── TextureRect (heart icon)
    │   └── Label  "×3"
    └── Label  "Coins: 12" (top right)
```

```gdscript
# hud.gd
extends CanvasLayer
@onready var hearts: Label = %HeartsLabel
@onready var coins: Label = %CoinsLabel

func update_health(value: int) -> void:
	hearts.text = "×%d" % value

func update_coins(value: int) -> void:
	coins.text = "Coins: %d" % value
	var t := create_tween()
	t.tween_property(coins, "scale", Vector2(1.3, 1.3), 0.08)
	t.tween_property(coins, "scale", Vector2.ONE, 0.12)
```

The HUD only **displays**; it listens to signals from the player or game state (lesson 3.2).

## Menus and pausing

A pause menu: a `CanvasLayer` with a panel and buttons, hidden by default. Pausing uses the scene tree:

```gdscript
# pause_menu.gd
extends CanvasLayer

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS      # keep running while the tree is paused
	hide()

func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("pause"):
		toggle()

func toggle() -> void:
	get_tree().paused = not get_tree().paused
	visible = get_tree().paused
	if visible:
		%ResumeButton.grab_focus()               # so gamepad and keyboard navigation work

func _on_resume_button_pressed() -> void:
	toggle()
```

`process_mode` decides which nodes keep running while paused (Inherit, Pausable, When Paused, Always, Disabled).

## Themes, readability and accessibility

- A **Theme** resource sets fonts, colours and styles for all controls in one place.
- Use readable font sizes (test on the smallest target screen), strong contrast, and don't rely on colour alone (add icons or text).
- Support **focus navigation** for gamepads and keyboards: set focus neighbours and call `grab_focus()`.
- Offer settings: volume per bus, key rebinding, screen shake and flashing toggles, text size, subtitles.
- Prepare for **localisation**: use `tr("KEY")` with translation files, and let containers resize for longer text (Russian strings are often longer than English).

## Common mistakes

- **Absolute positions** that break on other resolutions.
- **HUD as a child of the camera or player** instead of a CanvasLayer.
- **Menus that can't be used with a gamepad.**
- **Game logic inside UI scripts.**
- **Forgetting process_mode**, so the pause menu itself freezes.

## Try it

Build a main menu with Play, Settings and Quit buttons that works with mouse, keyboard and gamepad.

Possible answer: a `Control` (Full Rect) with a `CenterContainer` holding a `VBoxContainer` of three buttons; call `$PlayButton.grab_focus()` in `_ready`; connect `pressed` signals to change to the first level, open a settings panel, and call `get_tree().quit()`; check that focus neighbours move correctly with arrow keys and the D-pad.

## Summary

- Build UI from Control nodes using anchors and containers so it adapts to any screen.
- Put the HUD on a CanvasLayer driven by signals; implement pause with `get_tree().paused` and `process_mode`.
- Use themes, readable text, focus navigation, accessibility settings and localisation from the start.

## Key terms

- **Control:** The base class of Godot UI nodes.
- **Container:** A node that lays out its children automatically.
- **Anchor:** Ties a control's edges to its parent's edges.
- **CanvasLayer:** A layer drawn independently of the camera.
- **process_mode:** Whether a node runs while the game is paused.
- **Focus:** Which control receives keyboard or gamepad input.
