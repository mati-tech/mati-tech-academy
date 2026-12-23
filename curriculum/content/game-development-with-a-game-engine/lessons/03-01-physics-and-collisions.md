---
title: Physics and collisions
module: 3
position: 1
minutes: 30
objectives:
  - Choose between character, rigid and static bodies
  - Use collision layers and masks
  - Detect overlaps with areas
skills: [gameplay-programming]
sources:
  - title: "Godot docs: physics introduction"
    url: https://docs.godotengine.org/en/stable/tutorials/physics/physics_introduction.html
  - title: "Godot docs: collision layers and masks"
    url: https://docs.godotengine.org/en/stable/tutorials/physics/physics_introduction.html#collision-layers-and-masks
---

## Why this matters

Players walk on floors, bullets hit enemies, coins get collected, crates tumble. Choosing the right physics node for each object, and setting which objects can touch which, is the difference between clean gameplay and bugs such as enemies blocking each other's bullets or the player getting stuck in walls.

## Physics bodies

| Node | Moved by | Use for |
|---|---|---|
| `StaticBody2D` | Nothing (doesn't move, or moves by animation) | Walls, floors, platforms |
| `CharacterBody2D` | Your code, via `velocity` and `move_and_slide()` | Players, enemies, NPCs |
| `RigidBody2D` | The physics engine (forces, gravity, impulses) | Crates, balls, ragdolls, debris |
| `AnimatableBody2D` | Animation or code, pushing others correctly | Moving platforms, doors |
| `Area2D` | Doesn't collide; **detects** overlaps | Pickups, triggers, hitboxes, damage zones, water |

Every body and area needs at least one `CollisionShape2D` (or polygon). Prefer simple shapes (rectangles, circles, capsules): they're faster and more predictable than detailed polygons.

## Character bodies

`move_and_slide()` moves by `velocity`, slides along surfaces and updates `is_on_floor()`, `is_on_wall()`, `is_on_ceiling()`. After it, `get_slide_collision_count()` and `get_slide_collision(i)` report what was hit. Set `up_direction` (default `Vector2.UP`) and `floor_max_angle` to control what counts as floor.

## Rigid bodies

Don't set a rigid body's position directly every frame; apply forces or impulses (`apply_central_impulse(Vector2(0, -400))`), or set its velocity in `_integrate_forces`. Mass, friction and bounce come from its properties and `PhysicsMaterial`.

## Collision layers and masks

Each physics object has:

- **Layers**: which groups it **is in**.
- **Mask**: which groups it **looks for** (collides with or detects).

Object A detects object B if A's mask includes one of B's layers. Name the layers in **Project Settings → Layer Names → 2D Physics**. Underneath they're bits in a number:

```python
LAYERS = {"world": 1, "player": 2, "enemies": 3, "player_bullets": 4, "enemy_bullets": 5, "pickups": 6}
bit = lambda name: 1 << (LAYERS[name] - 1)
def mask(*names): return sum(bit(n) for n in names)

objects = {   # name: (layer it is on, what it looks for)
    "player":        (bit("player"), mask("world", "enemies", "enemy_bullets", "pickups")),
    "enemy":         (bit("enemies"), mask("world", "player", "player_bullets")),
    "player_bullet": (bit("player_bullets"), mask("world", "enemies")),
    "enemy_bullet":  (bit("enemy_bullets"), mask("world", "player")),
    "coin":          (bit("pickups"), mask("player")),
}
def detects(a, b): return bool(objects[a][1] & objects[b][0])
for a, b in [("player_bullet", "enemy"), ("player_bullet", "player"), ("enemy", "enemy"),
             ("enemy_bullet", "enemy"), ("coin", "player"), ("player", "coin")]:
    print(f"{a:14} detects {b:7}: {detects(a, b)}")
print("player's mask as a number:", objects["player"][1], "=", bin(objects["player"][1]))
```

```text
player_bullet  detects enemy  : True
player_bullet  detects player : False
enemy          detects enemy  : False
enemy_bullet   detects enemy  : False
coin           detects player : True
player         detects coin   : True
player's mask as a number: 53 = 0b110101
```

Player bullets hit enemies but not the player; enemies don't block each other; enemy bullets pass through enemies. Getting this table right early prevents many bugs.

## Areas: hitboxes and triggers

`Area2D` emits `body_entered`, `body_exited`, `area_entered` and `area_exited`. A common pattern is **hitboxes** (areas on weapons) and **hurtboxes** (areas on characters that can be damaged), on separate layers, so attacks are detected without physical pushing. Areas can also change gravity or damping inside them (water, wind zones).

## Tunnelling

Fast, small objects can pass through thin walls between physics steps. Remedies: thicker colliders, lower speeds, more physics ticks, **continuous collision detection** on rigid bodies (`continuous_cd`), or a `RayCast2D`/`ShapeCast2D` along the path for bullets.

## Common mistakes

- **Using RigidBody2D for the player** and fighting the physics engine.
- **Everything on layer 1**, so everything collides with everything.
- **Scaling physics nodes** instead of shapes.
- **Complex polygon colliders** where a capsule would do.
- **Moving static bodies every frame** (use AnimatableBody2D).

## Try it

Set up layers for a shooter where the player's bullets hit enemies and destructible crates, crates block everyone, and pickups are collected only by the player.

Possible answer: layers: world, player, enemies, crates, player bullets, pickups. Player: layer player; mask world, enemies, crates, pickups. Enemies: layer enemies; mask world, player, crates, player bullets. Crates: layer crates; mask world, player, enemies, player bullets. Player bullets: layer player bullets; mask world, enemies, crates. Pickups (Area2D): layer pickups; mask player.

## Summary

- Static bodies for level geometry, character bodies for code-driven movement, rigid bodies for simulated objects, areas for detection.
- Layers say what an object is; masks say what it looks for; plan them as a table early.
- Use simple shapes, hitbox and hurtbox areas, and guard against tunnelling for fast objects.

## Key terms

- **CharacterBody2D:** A body moved by code with collision response.
- **RigidBody2D:** A body simulated by the physics engine.
- **Area2D:** A region that detects overlaps.
- **Collision layer / mask:** What an object is / what it detects.
- **Hitbox / hurtbox:** Areas for dealing and receiving damage.
- **Tunnelling:** A fast object passing through a collider between steps.
