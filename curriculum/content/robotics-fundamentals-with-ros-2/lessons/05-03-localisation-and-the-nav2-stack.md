---
title: Localisation and the Nav2 stack
module: 5
position: 3
minutes: 45
objectives:
  - Localise with a particle filter
  - Describe the Nav2 architecture
  - Configure navigation goals
skills: [robot-estimation-navigation, ros2-development]
sources:
  - title: "Nav2 documentation"
    url: https://docs.nav2.org/
  - title: "Fox, Burgard, Dellaert and Thrun: Monte Carlo localization (1999)"
    url: https://cdn.aaai.org/AAAI/1999/AAAI99-050.pdf
  - title: "Macenski et al.: The Marathon 2, a navigation system (IROS 2020)"
    url: https://arxiv.org/abs/2003.00368
---

## Why this matters

With a saved map (lesson 5.1), a robot still has to answer "where am I on this map?" every moment, starting possibly from no idea at all (after being switched on or picked up and moved: the "kidnapped robot" problem). **Monte Carlo localisation** with a particle filter answers it robustly, and it's what Nav2's AMCL node does. Nav2 then combines localisation with planning, control and recovery into the navigation system used on thousands of ROS 2 robots.

## Particle filters

A particle filter represents the robot's belief as many **particles**, each a guess of the pose with a weight:

1. **Predict**: move every particle by the odometry, with added noise (so particles spread as uncertainty grows).
2. **Weight**: compare what each particle would see from its pose with the actual sensor reading; particles that match well get higher weights.
3. **Resample**: draw a new set of particles in proportion to weights, so good guesses multiply and bad ones disappear.

Unlike a Kalman filter, a particle filter can represent several hypotheses at once ("I'm in corridor A or corridor B"), which matters in buildings with repeated structures.

## Localising in a corridor with doors

The example localises a robot in a 1D corridor that has doors at certain positions (a simple "map"). It starts with no idea where it is (particles spread uniformly), moves, and senses only "door" or "wall" beside it:

```python
import numpy as np
rng = np.random.default_rng(14)
length, doors = 20.0, [2.0, 3.0, 8.0, 14.0, 15.0]
def sees_door(x): return any(abs(x - d) < 0.4 for d in doors)
n = 2000; particles = rng.uniform(0, length, n); weights = np.ones(n) / n
true_x = 1.0
for step in range(14):
    move = 1.0
    true_x = (true_x + move * rng.normal(1, 0.05)) % length
    particles = (particles + move + rng.normal(0, 0.1, n)) % length              # predict with noisy odometry
    z = sees_door(true_x) if rng.random() > 0.1 else not sees_door(true_x)       # sensor is right 90% of the time
    likelihood = np.where(np.array([sees_door(p) for p in particles]) == z, 0.9, 0.1)
    weights = weights * likelihood; weights /= weights.sum()                     # weight
    if 1 / np.sum(weights ** 2) < n / 2:                                          # resample when particles degenerate
        particles = particles[rng.choice(n, n, p=weights)]; weights = np.ones(n) / n
    hist, edges = np.histogram(particles, bins=20, range=(0, length), weights=weights)
    top = np.argsort(hist)[::-1][:2]
    if step in (0, 2, 5, 9, 13):
        est = np.sum(particles * weights)
        print(f"step {step + 1:2d}: true {true_x:5.2f} m, sensed {'door' if z else 'wall'}; most likely cells "
              f"{edges[top[0]]:.0f}-{edges[top[0]] + 1:.0f} m ({hist[top[0]]:.0%}), {edges[top[1]]:.0f}-{edges[top[1]] + 1:.0f} m ({hist[top[1]]:.0%})")
near = np.sum(weights[np.abs((particles - true_x + length / 2) % length - length / 2) < 1.0])
print(f"final belief within 1 m of the true pose: {near:.0%}")
```

```text
step  1: true  2.07 m, sensed wall; most likely cells 16-17 m (7%), 4-5 m (7%)
step  3: true  4.07 m, sensed wall; most likely cells 8-9 m (17%), 9-10 m (16%)
step  6: true  7.05 m, sensed wall; most likely cells 12-13 m (23%), 11-12 m (23%)
step 10: true 11.05 m, sensed wall; most likely cells 10-11 m (26%), 11-12 m (24%)
step 14: true 15.05 m, sensed door; most likely cells 14-15 m (45%), 15-16 m (44%)
final belief within 1 m of the true pose: 90%
```

The first reading was wrong (the robot was at a door but the sensor said "wall", one of its 10% errors), and "wall" fits most of the corridor anyway, so early beliefs are spread out and, for a few steps, centred in the wrong place. As the robot moves and sees the sequence of doors and walls, only hypotheses consistent with the whole history survive: by step 10 the most likely cells surround the true position, and at the end most of the belief sits within a metre of it. Along the way the filter held several separate hypotheses at once (the door pairs at 2–3 m and 14–15 m look alike), exactly the multi-modal belief a Kalman filter can't represent. AMCL does this in 2D with lidar scans matched against the occupancy grid, and adapts the number of particles to its uncertainty.

## The Nav2 stack

```text
            NavigateToPose action (goal from an app, RViz or a fleet manager)
                         │
                 bt_navigator (behaviour tree)
          ┌──────────────┼───────────────────┐
   planner_server   controller_server   behavior_server (recoveries: spin, back up, wait)
   (global costmap)  (local costmap)
          │              │ /cmd_vel → velocity smoother → collision monitor → robot base
   map_server ── AMCL (map → odom)  +  odometry / robot_localization (odom → base_link)
```

Lifecycle management starts nodes in order and can bring the system down safely. Configuration lives in a YAML parameter file (robot footprint, costmap layers, planner and controller plug-ins, AMCL parameters). Typical use: `ros2 launch nav2_bringup bringup_launch.py map:=warehouse.yaml`, set the initial pose in RViz ("2D Pose Estimate"), then send goals ("Nav2 Goal") or call the `navigate_to_pose` action from code (`nav2_simple_commander` makes this a few lines of Python).

## Common mistakes

- **No initial pose**, so AMCL starts from the wrong guess.
- **Too few particles** in large or symmetric environments.
- **Odometry noise parameters** far from reality (particles spread too little or too much).
- **Maps that no longer match** the environment (moved shelves).
- **Footprint and costmap settings** copied from another robot.

## Try it

After a battery swap, a warehouse robot is placed in a different aisle and AMCL confidently reports its old location. Why, and how can the system recover?

Possible answer: this is the kidnapped robot problem: all particles are concentrated at the old pose, so none are near the true pose and the filter can't recover by itself. Solutions: re-initialise localisation (a new initial pose from an operator, a docking station or a known marker such as an AprilTag at the swap station), use global localisation (spread particles over the whole map, AMCL's `reinitialize_global_localization` service), and AMCL's random particle injection (recovery parameters) when scan matching quality drops; also detect the problem by monitoring how well scans match the map.

## Summary

- Particle filters localise by predicting particles with odometry, weighting them by how well they explain sensor data, and resampling.
- They handle global localisation and several hypotheses; AMCL applies this with lidar and occupancy grids.
- Nav2 combines map server, AMCL, planners, controllers, recoveries and behaviour trees, configured by YAML and driven by the NavigateToPose action.

## Key terms

- **Localisation:** Estimating a robot's pose on a known map.
- **Particle filter:** Representing belief with weighted samples.
- **Resampling:** Replacing particles in proportion to their weights.
- **AMCL:** Adaptive Monte Carlo localisation, the ROS particle filter localiser.
- **Kidnapped robot problem:** Recovering after being moved without the robot knowing.
