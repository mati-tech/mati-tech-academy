---
title: Input and player control
module: 2
position: 3
minutes: 30
objectives:
  - Use the input map and actions
  - Build a responsive platformer controller
  - Handle keyboard, gamepad and touch
skills: [gameplay-programming]
sources:
  - title: "Godot docs: Input examples"
    url: https://docs.godotengine.org/en/stable/tutorials/inputs/input_examples.html
  - title: "Godot docs: CharacterBody2D"
    url: https://docs.godotengine.org/en/stable/classes/class_characterbody2d.html
  - title: "Godot docs: kinematic character (2D)"
    url: https://docs.godotengine.org/en/stable/tutorials/physics/kinematic_character_2d.html
---

## Why this matters

Players judge a game in the first seconds by how the character responds. Controls that ignore a jump pressed a moment too early, or punish stepping off a ledge a frame late, feel unfair even if they're technically correct. Good input handling is precise **and** forgiving, and works across keyboard, gamepad and touch.

## The input map

Don't hard-code keys. In **Project Settings → Input Map**, define **actions** such as `move_left`, `move_right`, `jump`, `attack`, and bind several inputs to each (A and Left arrow and gamepad left stick for `move_left`). Code then asks about actions:

| Call | Use |
|---|---|
| `Input.is_action_pressed("jump")` | Held down this frame |
| `Input.is_action_just_pressed("jump")` | Pressed this frame |
| `Input.is_action_just_released("jump")` | Released this frame |
| `Input.get_axis("move_left", "move_right")` | −1 to 1 (analog-friendly) |
| `Input.get_vector(...)` | A normalised 2D direction with dead zone |
| `_unhandled_input(event)` | Events not consumed by the UI (clicks, key presses) |

Players can then rebind keys, and gamepads work automatically.

## A platformer controller

```gdscript
extends CharacterBody2D

@export var speed := 220.0
@export var jump_velocity := -430.0
@export var coyote_time := 0.1          # seconds after leaving a ledge when jumping still works
@export var jump_buffer := 0.12         # seconds a jump press is remembered before landing
var gravity: float = ProjectSettings.get_setting("physics/2d/default_gravity")
var coyote_timer := 0.0
var buffer_timer := 0.0

func _physics_process(delta: float) -> void:
	if is_on_floor():
		coyote_timer = coyote_time
	else:
		coyote_timer -= delta
		velocity.y += gravity * delta

	if Input.is_action_just_pressed("jump"):
		buffer_timer = jump_buffer
	else:
		buffer_timer -= delta

	if buffer_timer > 0.0 and coyote_timer > 0.0:
		velocity.y = jump_velocity
		buffer_timer = 0.0
		coyote_timer = 0.0

	if Input.is_action_just_released("jump") and velocity.y < 0.0:
		velocity.y *= 0.5                    # variable jump height: short tap, short jump

	velocity.x = Input.get_axis("move_left", "move_right") * speed
	move_and_slide()
```

Three forgiveness techniques:

- **Coyote time**: you can still jump for a moment after running off a ledge.
- **Jump buffering**: a jump pressed just before landing still happens on landing.
- **Variable jump height**: releasing early cuts the jump short, giving control.

A small simulation shows the difference for a player who presses jump 4 physics frames after leaving a platform:

```python
def jumps(coyote_frames, press_frame, left_ground_frame=10):
    on_floor = press_frame < left_ground_frame
    in_coyote = left_ground_frame <= press_frame < left_ground_frame + coyote_frames
    return on_floor or in_coyote

for coyote in [0, 6]:                                 # 0 frames vs 0.1 s at 60 Hz
    print(f"coyote time {coyote:>1} frames: jump pressed 4 frames after the ledge -> {'JUMPS' if jumps(coyote, 14) else 'falls'}")

def buffered(buffer_frames, press_frame, land_frame=50):
    return land_frame - press_frame <= buffer_frames   # was the press recent enough when we landed?
for buf in [0, 7]:
    print(f"jump buffer {buf} frames: pressed 5 frames before landing -> {'jumps on landing' if buffered(buf, 45) else 'press ignored'}")
```

```text
coyote time 0 frames: jump pressed 4 frames after the ledge -> falls
coyote time 6 frames: jump pressed 4 frames after the ledge -> JUMPS
jump buffer 0 frames: pressed 5 frames before landing -> press ignored
jump buffer 7 frames: pressed 5 frames before landing -> jumps on landing
```

## Gamepads and touch

- Analog sticks need **dead zones** (set per action in the input map) so a resting stick doesn't drift.
- Show the right **button prompts** for the device the player last used.
- For mobile, use `TouchScreenButton` nodes or a virtual joystick, and make touch targets large.
- Support **rebinding** and accessibility options (hold vs toggle, remappable controls).

## Common mistakes

- **Hard-coded keys** (`KEY_W`) instead of actions.
- **`is_action_pressed` for one-shot actions** like jumping (it repeats while held).
- **Reading input in `_process` and moving in `_physics_process`** inconsistently, missing presses.
- **No dead zone**, causing drift.
- **Unforgiving timing** that feels like the game ignored the player.

## Try it

Add a dash: pressing `dash` gives a burst of 600 px/s in the facing direction for 0.15 s, with a 0.8 s cooldown.

Possible answer: keep `facing` (−1 or 1) from the last horizontal input, a `dash_time` and a `dash_cooldown`. On `is_action_just_pressed("dash")` with cooldown ≤ 0, set `dash_time = 0.15` and `dash_cooldown = 0.8`. While `dash_time > 0`, set `velocity = Vector2(facing * 600, 0)`, skip gravity and normal movement, and subtract delta from both timers each physics frame.

## Summary

- Define actions in the input map and query them in code, so rebinding and gamepads work.
- Build platformer control with gravity, `just_pressed` jumps, coyote time, jump buffering and variable jump height.
- Support dead zones, device-specific prompts, touch controls and accessibility options.

## Key terms

- **Input action:** A named input bound to one or more keys or buttons.
- **Coyote time:** A grace period for jumping after leaving a ledge.
- **Jump buffer:** Remembering a jump press for a short time.
- **Dead zone:** Ignored range around an analog stick's centre.
- **Variable jump height:** Jump height controlled by how long the button is held.
