---
title: Final check
module: 6
position: 3
minutes: 30
objectives:
  - Review the main ideas of the whole course
  - Plan a game from idea to release
  - Show the course outcomes in a final quiz
skills: [game-engine-scripting, gameplay-programming, game-design-production]
sources:
  - title: "Godot Engine documentation"
    url: https://docs.godotengine.org/en/stable/
  - title: "Game Programming Patterns"
    url: https://gameprogrammingpatterns.com/
---

## You've reached the end

You can now make and ship 2D games with Godot: build scenes from nodes; script in GDScript; write frame-rate-independent movement with vectors, acceleration and forgiving controls; use physics bodies, areas, layers and masks; structure games with instancing, signals, groups and autoloads; build levels with tilemaps and cameras; add animation, audio and juice; program enemies with state machines and A* pathfinding; build UI and menus; save and load safely; design core loops and balance, and playtest; profile and optimise; and export and publish. The final quiz checks the ideas; the capstone asks you to make and publish a complete small game.

## Review: what you can now do

| Module | You can… |
| --- | --- |
| 1. Getting started | Explain what engines do; build scenes from nodes; write GDScript with callbacks and exports |
| 2. Movement and input | Use delta time and fixed physics; move with vectors and acceleration; add coyote time and buffers |
| 3. Building worlds | Choose bodies and areas; set layers and masks; use signals; build tile levels with cameras |
| 4. Life and behaviour | Animate and add audio and juice; write FSM enemies; pathfind with A* and navigation agents |
| 5. A complete game | Build HUDs and pause menus; save versioned data to user://; design loops and playtest |
| 6. Shipping | Profile and pool; export release builds; publish with a checklist |

## Plan a game from idea to release

Before the quiz, plan a two-month project: a small action-platformer.

- **Week 1**: one-page concept and core loop (run, jump, stomp enemies, collect gems, reach the exit); grey-box prototype of the controller with coyote time and buffering; first playtest.
- **Weeks 2–3**: player scene, two enemy types with state machines, collisions with planned layers, three levels with TileMapLayers and camera limits.
- **Weeks 4–5**: art pass, animations, sounds and juice; HUD, main menu, pause menu, settings; GameState autoload and versioned save.
- **Week 6**: five more levels following a difficulty curve; playtests with five new players; fix difficulty spikes.
- **Week 7**: profiling on a low-end laptop and a phone, pooling for particles; export web and Windows builds; release checklist.
- **Week 8**: publish on itch.io with a GIF and description; collect feedback; ship version 1.1.

## Where to go next

- **Courses here:** Linear Algebra for Computing (3D maths), C# Programming (Godot C# and Unity), C++ Programming (engines and GDExtension), Computer Architecture.
- **Practice:** join a game jam, remake a classic (Pong, Breakout, Snake, a Mario-style level) to learn systems, and move into 3D with Godot's 3D nodes.
- **Reading:** *Game Programming Patterns* (Nystrom), *The Art of Game Design* (Schell), Red Blob Games articles, the Godot documentation's tutorials.

## Key terms

- **Scene:** A reusable tree of nodes.
- **Delta time:** Seconds since the last update, used for frame-rate independence.
- **Signal:** An event that other nodes can connect to.
- **State machine:** States and transitions organising behaviour.
- **Core loop:** The main repeated activity of a game.
