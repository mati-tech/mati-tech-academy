---
title: Vectors and movement
module: 2
position: 2
minutes: 30
objectives:
  - Use vectors for position, velocity and direction
  - Normalise, add and scale vectors
  - Implement acceleration and friction
skills: [gameplay-programming]
sources:
  - title: "Godot docs: vector math"
    url: https://docs.godotengine.org/en/stable/tutorials/math/vector_math.html
  - title: "Godot docs: Vector2 class"
    url: https://docs.godotengine.org/en/stable/classes/class_vector2.html
---

## Why this matters

Positions, velocities, directions, forces, aiming and knockback are all **vectors**. Most movement bugs (diagonal movement that's faster, enemies that jitter, bullets flying the wrong way) are vector mistakes. A small amount of vector maths makes movement feel right and code much simpler.

## Vectors in games

A 2D vector `(x, y)` can mean a **position** (a point), a **displacement** or **velocity** (an arrow with direction and length), or a **direction** (an arrow of length 1). In Godot's 2D coordinates, **y points down**.

| Operation | Meaning | Godot |
|---|---|---|
| `a + b` | Move by an offset; combine velocities | `a + b` |
| `a - b` | Arrow from b to a (direction to a target) | `target - position` |
| `v * k` | Scale (speed up, slow down) | `v * 2.0` |
| Length | Distance or speed | `v.length()`, `a.distance_to(b)` |
| Normalise | Keep direction, length 1 | `v.normalized()` |
| Dot product | How aligned two directions are (1 same, 0 perpendicular, −1 opposite) | `a.dot(b)` |
| Angle | Direction as an angle | `v.angle()`, `Vector2.from_angle(a)`, `v.rotated(a)` |
| Lerp | Move part of the way towards | `a.lerp(b, t)`, `move_toward` |

```python
import math

def length(v): return math.hypot(*v)
def normalise(v):
    l = length(v)
    return (v[0] / l, v[1] / l) if l else (0.0, 0.0)
def dot(a, b): return a[0] * b[0] + a[1] * b[1]

raw = (1, -1)                                       # right + up pressed together
print(f"raw diagonal input length {length(raw):.3f} -> moving {length(raw) * 200:.0f} px/s instead of 200")
d = normalise(raw)
print(f"normalised {tuple(round(c, 3) for c in d)} -> {length(d) * 200:.0f} px/s")

enemy, player = (100, 300), (400, -100)
to_player = (player[0] - enemy[0], player[1] - enemy[1])
print(f"distance to player {length(to_player):.0f} px; chase direction {tuple(round(c, 2) for c in normalise(to_player))}")

facing = (1, 0)                                     # enemy looks right
cone = math.cos(math.radians(45))                   # 90° vision cone
print(f"player in vision cone: {dot(facing, normalise(to_player)) > cone} (dot {dot(facing, normalise(to_player)):.2f} vs {cone:.2f})")
```

```text
raw diagonal input length 1.414 -> moving 283 px/s instead of 200
normalised (0.707, -0.707) -> 200 px/s
distance to player 500 px; chase direction (0.6, -0.8)
player in vision cone: False (dot 0.60 vs 0.71)
```

Normalising fixes the classic bug where diagonal movement is about 41% faster. The dot product gives a cheap "is the player in front of me?" check.

## Velocity, acceleration and friction

Instead of jumping straight to full speed, good-feeling movement **accelerates** towards a target velocity and **decelerates** with friction:

```gdscript
extends CharacterBody2D

@export var max_speed := 260.0
@export var acceleration := 1800.0
@export var friction := 2200.0

func _physics_process(delta: float) -> void:
	var input := Input.get_vector("move_left", "move_right", "move_up", "move_down")   # already normalised
	if input != Vector2.ZERO:
		velocity = velocity.move_toward(input * max_speed, acceleration * delta)
	else:
		velocity = velocity.move_toward(Vector2.ZERO, friction * delta)
	move_and_slide()                                   # moves by velocity * delta and handles collisions
```

The same idea in Python, to see the numbers:

```python
def move_toward(v, target, max_delta):
    diff = target - v
    return target if abs(diff) <= max_delta else v + max_delta * (1 if diff > 0 else -1)

v, dt, frames = 0.0, 1 / 60, []
for frame in range(1, 31):
    v = move_toward(v, 260.0 if frame <= 15 else 0.0, (1800 if frame <= 15 else 2200) * dt)
    if frame in (1, 5, 9, 15, 16, 20, 23, 30): frames.append(f"f{frame}:{v:.0f}")
print("speed (px/s) by frame:", " ".join(frames))
```

```text
speed (px/s) by frame: f1:30 f5:150 f9:260 f15:260 f16:223 f20:77 f23:0 f30:0
```

The character reaches full speed in about 9 frames (0.15 s) and stops in about 8: responsive, but not robotic. Tuning acceleration and friction is a big part of **game feel** (lesson 4.1).

## Gravity and jumping

For platformers, add gravity to the vertical velocity every physics frame, and set a negative vertical velocity to jump:

```gdscript
velocity.y += gravity * delta
if is_on_floor() and Input.is_action_just_pressed("jump"):
	velocity.y = jump_velocity        # negative because y points down
```

## Common mistakes

- **Not normalising input** (fast diagonals).
- **Forgetting y points down** in 2D.
- **Normalising a zero vector** (check length first; Godot returns zero safely).
- **Setting position directly** for physics bodies instead of velocity plus `move_and_slide()`.
- **Multiplying velocity by delta before `move_and_slide()`** (it already applies delta).

## Try it

Make an enemy turn to face and move towards the player at 120 px/s, but only when the player is within 300 pixels.

Possible answer:

```gdscript
func _physics_process(delta: float) -> void:
	var to_player := player.global_position - global_position
	if to_player.length() < 300.0:
		velocity = to_player.normalized() * 120.0
		rotation = to_player.angle()
	else:
		velocity = Vector2.ZERO
	move_and_slide()
```

## Summary

- Vectors represent positions, velocities and directions; subtraction gives direction to a target, normalising gives unit directions.
- Normalise input to avoid fast diagonals; the dot product measures alignment for vision cones and aiming.
- Accelerate and decelerate towards target velocities with move_toward, and let move_and_slide apply velocity and collisions.

## Key terms

- **Vector:** A quantity with direction and length.
- **Normalisation:** Scaling a vector to length 1.
- **Dot product:** A measure of how aligned two vectors are.
- **Velocity:** Rate of change of position.
- **Acceleration:** Rate of change of velocity.
- **move_and_slide():** Godot's movement with collision response for character bodies.
