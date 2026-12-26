---
title: "Case study: a warehouse delivery robot"
module: 6
position: 1
minutes: 45
objectives:
  - Design a robot system end to end
  - Integrate perception, planning and control
  - Measure performance
skills: [ros2-development, robot-estimation-navigation]
sources:
  - title: "Nav2 documentation"
    url: https://docs.nav2.org/
  - title: "Open-RMF: Robotics middleware framework for fleets"
    url: https://www.open-rmf.org/
  - title: "ISO 3691-4: Industrial trucks, driverless trucks and their systems"
    url: https://www.iso.org/standard/70660.html
---

## Why this matters

Individual techniques only matter when they work together, day after day, in a real environment with people, forklifts, Wi-Fi dead zones and changing layouts. This case study designs an autonomous mobile robot (AMR) that carries totes between picking stations and packing in a distribution centre, and shows how teams measure whether it's good enough, which is usually about reliability, not cleverness.

## Requirements

- Move totes (up to 30 kg) between 12 picking stations and 3 packing stations across a 120 × 80 m building, 16 hours a day.
- Share aisles with people and manual carts; maximum 1.2 m/s, slower near people.
- Target: 98% of missions completed without human help; an average mission under 4 minutes; at most one intervention per robot per shift.

## Architecture

| Layer | Choice |
|---|---|
| Hardware | Differential drive base, two safety-rated 2D lidars (front and rear) with protective fields, a 3D depth camera for overhangs, bumpers, IMU, emergency stop buttons |
| Drivers and control | `ros2_control` with `diff_drive_controller`; robot description in URDF |
| Localisation | AMCL on a map made with slam_toolbox, fused odometry/IMU with robot_localization, AprilTags at stations for precise docking |
| Navigation | Nav2: Smac planner, MPPI controller, costmaps with obstacle, voxel and inflation layers, keep-out and speed-limit zones near packing areas |
| Missions | A mission node calling NavigateToPose and a docking action; fleet management (Open-RMF or a vendor system) assigns missions and manages traffic between robots |
| Safety | Safety PLC monitoring lidar fields and e-stops independently of ROS (lesson 6.2) |
| Operations | Rolling ros2 bag recording, metrics to a dashboard, remote monitoring, map updates when layouts change |

## Measuring performance

Pilots generate mission logs; the team computes the KPIs that matter. The example simulates a week of missions for 8 robots, including occasional failures (blocked aisles, localisation loss, docking failures), and computes the metrics against the targets:

```python
import numpy as np
from collections import Counter
rng = np.random.default_rng(31)
robots, shifts, missions_per_shift = 8, 10, 90
failure_rates = {"blocked aisle (waited > 2 min)": 0.006, "localisation lost": 0.002, "docking failed after retries": 0.004, "e-stop by staff": 0.003}
records = []
for robot in range(robots):
    for shift in range(shifts):
        for m in range(missions_per_shift):
            duration = rng.gamma(9, 0.33)                              # minutes
            failure = next((name for name, p in failure_rates.items() if rng.random() < p), None)
            if failure: duration += rng.uniform(3, 15)                # waiting for a human
            records.append((robot, shift, duration, failure))
n = len(records)
fails = Counter(f for *_, f in records if f)
per_shift = Counter((r, s) for r, s, _, f in records if f)
completion = 1 - sum(fails.values()) / n
mean_dur = np.mean([d for *_, d, _ in records])
interventions_per_shift = sum(fails.values()) / (robots * shifts)
print(f"{n} missions; autonomous completion {completion:.2%} (target 98%); mean mission {mean_dur:.1f} min (target < 4)")
print(f"interventions per robot per shift: {interventions_per_shift:.2f} (target <= 1); worst shift {max(per_shift.values())}")
print("failure causes:", fails.most_common())
print(f"mean missions between interventions: {n / sum(fails.values()):.0f}")
```

```text
7200 missions; autonomous completion 98.61% (target 98%); mean mission 3.1 min (target < 4)
interventions per robot per shift: 1.25 (target <= 1); worst shift 4
failure causes: [('blocked aisle (waited > 2 min)', 38), ('docking failed after retries', 25), ('e-stop by staff', 25), ('localisation lost', 12)]
mean missions between interventions: 72
```

The fleet meets the completion and duration targets but misses the intervention target: 1.25 interventions per robot per shift on average, and one shift needed four. At 90 missions per shift, even 98.6% completion means more than one rescue per robot per day, which is why intervention rates, not completion percentages, decide whether staff accept robots. The failure breakdown tells the team where to work next: blocked aisles dominate (a process issue: carts left in aisles, or a planner that could reroute instead of waiting), followed by docking failures (marker placement, approach tolerances) and e-stops by staff (perhaps robots behaving in ways people find unsettling). Fixing the top cause typically gives more than any algorithm upgrade.

## Lessons from real deployments

- Most problems are at the **edges**: docking, doors, lifts, Wi-Fi handovers, map changes, unusual obstacles (pallet forks, hanging cables).
- **People** behave unpredictably and adapt to robots; involve staff early and design clear interactions (lights, sounds, slowing near people).
- **Observability** pays off: every intervention should come with a recorded bag and a cause label.
- **Change management**: layout changes need map updates and re-validation.

## Common mistakes

- **Optimising algorithms** while operational issues cause most failures.
- **No failure taxonomy**, so interventions can't be analysed.
- **Pilots too short** to see rare failures.
- **Ignoring fleet effects** (robots blocking each other).
- **Skipping staff training** and communication.

## Try it

After a layout change, docking failures triple at two stations. What's your investigation plan?

Possible answer: pull the recorded bags for failed dockings at those stations; check in RViz whether localisation is accurate near them (the map may no longer match: moved racks change scan matching), whether the AprilTags are still visible and correctly positioned in the new layout, and whether new obstacles enter the docking approach; update the map and station poses, re-survey marker positions, adjust approach parameters if needed, and verify with repeated docking trials before returning the stations to service.

## Summary

- A real AMR combines safety-rated hardware, ros2_control, localisation, Nav2, mission logic, fleet management and operations tooling.
- Success is measured with operational KPIs: autonomous completion, mission time, interventions and their causes.
- Real-world problems cluster at edges (docking, doors, layout changes, people); observability and process fixes matter as much as algorithms.

## Key terms

- **AMR:** Autonomous mobile robot.
- **KPI:** Key performance indicator.
- **Intervention:** A human action needed to recover a robot.
- **Fleet management:** Software assigning missions and managing traffic for many robots.
- **Docking:** Precise approach to a station for loading or charging.
