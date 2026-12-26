---
title: Robot arms and inverse kinematics
module: 3
position: 3
minutes: 40
objectives:
  - Compute forward kinematics
  - Solve inverse kinematics for a simple arm
  - Recognise workspace limits
skills: [robot-motion-control]
sources:
  - title: "Lynch and Park: Modern Robotics, chapters 4 and 6 (forward and inverse kinematics)"
    url: https://hades.mech.northwestern.edu/index.php/Modern_Robotics
  - title: "MoveIt 2 documentation"
    url: https://moveit.picknik.ai/main/index.html
  - title: "Craig: Introduction to Robotics, Mechanics and Control"
    url: https://www.pearson.com/en-us/subject-catalog/p/introduction-to-robotics-mechanics-and-control/P200000003519
---

## Why this matters

A robot arm is told "put the gripper here", in Cartesian coordinates, but it can only move its joints. **Forward kinematics** (joint angles → gripper pose) tells you where the gripper is; **inverse kinematics** (desired pose → joint angles) tells you how to get there. IK can have several solutions (elbow up or down), or none if the target is out of reach, and near certain configurations (**singularities**) small movements need huge joint speeds. Every pick-and-place, welding and assembly task depends on these calculations, usually done for you by MoveIt in ROS 2, but you need to understand them to debug them.

## A planar two-link arm

Take an arm with two links of lengths l₁ and l₂ and joint angles θ₁ (shoulder) and θ₂ (elbow):

- Forward kinematics: x = l₁ cos θ₁ + l₂ cos(θ₁ + θ₂), y = l₁ sin θ₁ + l₂ sin(θ₁ + θ₂).
- Inverse kinematics (law of cosines): cos θ₂ = (x² + y² − l₁² − l₂²) / (2 l₁ l₂), so θ₂ = ±acos(...) (two solutions: elbow up and elbow down), then θ₁ = atan2(y, x) − atan2(l₂ sin θ₂, l₁ + l₂ cos θ₂).
- **Workspace**: reachable points lie between radius |l₁ − l₂| and l₁ + l₂.

Real industrial arms have six or seven joints; their FK uses chains of homogeneous transforms (lesson 1.3, often written with Denavit–Hartenberg parameters), and IK is solved analytically for common designs or numerically (Jacobian-based methods) otherwise.

## Solving IK and checking it

```python
import math
l1, l2 = 0.40, 0.30                                             # link lengths in metres
def fk(t1, t2):
    return (l1 * math.cos(t1) + l2 * math.cos(t1 + t2), l1 * math.sin(t1) + l2 * math.sin(t1 + t2))
def ik(x, y):
    c2 = (x * x + y * y - l1 * l1 - l2 * l2) / (2 * l1 * l2)
    if abs(c2) > 1: return []                                    # outside the workspace
    sols = []
    for t2 in (math.acos(c2), -math.acos(c2)):                   # elbow down, elbow up
        t1 = math.atan2(y, x) - math.atan2(l2 * math.sin(t2), l1 + l2 * math.cos(t2))
        sols.append((t1, t2))
    return sols
for target in [(0.5, 0.2), (0.7, 0.0), (0.05, 0.05), (0.8, 0.3)]:
    sols = ik(*target)
    if not sols: print(f"target {target}: unreachable (distance {math.hypot(*target):.2f} m, workspace {abs(l1 - l2):.2f} to {l1 + l2:.2f} m)"); continue
    desc = [f"({math.degrees(a):6.1f} deg, {math.degrees(b):6.1f} deg) -> FK {tuple(round(v, 3) for v in fk(a, b))}" for a, b in sols]
    print(f"target {target}: " + " | ".join(desc))
def jacobian_det(t1, t2): return l1 * l2 * math.sin(t2)           # zero at singularities (arm straight or folded)
for t2 in [90, 30, 5, 0]:
    print(f"elbow {t2:3d} deg: Jacobian determinant {jacobian_det(0, math.radians(t2)):.4f}")
```

```text
target (0.5, 0.2): ( -11.5 deg,   80.4 deg) -> FK (0.5, 0.2) | (  55.1 deg,  -80.4 deg) -> FK (0.5, 0.2)
target (0.7, 0.0): (  -0.0 deg,    0.0 deg) -> FK (0.7, 0.0) | (   0.0 deg,   -0.0 deg) -> FK (0.7, -0.0)
target (0.05, 0.05): unreachable (distance 0.07 m, workspace 0.10 to 0.70 m)
target (0.8, 0.3): unreachable (distance 0.85 m, workspace 0.10 to 0.70 m)
elbow  90 deg: Jacobian determinant 0.1200
elbow  30 deg: Jacobian determinant 0.0600
elbow   5 deg: Jacobian determinant 0.0105
elbow   0 deg: Jacobian determinant 0.0000
```

Each reachable target has two joint solutions, and forward kinematics confirms both reach the target (a good habit: always check IK with FK). At full extension, (0.7, 0), the two solutions collapse into one with the elbow straight: a **singularity**. Points farther than 0.7 m or closer than 0.1 m are unreachable. As the elbow straightens, the Jacobian determinant goes to zero: near singularities, moving the gripper in some directions needs enormous joint speeds, so motion planners avoid them.

## Arms in ROS 2

**MoveIt 2** provides IK solvers (KDL, TRAC-IK, analytical plug-ins), motion planning (OMPL, Pilz, STOMP) with collision checking against the robot's own body and the environment, and execution through `ros2_control` controllers (`FollowJointTrajectory` action). The robot's links, joints and limits come from its URDF; the planning setup comes from the MoveIt Setup Assistant.

## Common mistakes

- **Not checking reachability** before planning.
- **Ignoring joint limits** (a valid IK solution may need angles the joint can't reach).
- **Picking IK solutions inconsistently**, so the arm flips between elbow up and down.
- **Planning through singularities.**
- **Skipping collision checking** with the table or the robot itself.

## Try it

A two-link arm (0.4 m and 0.3 m) must reach a shelf at (0.2, 0.65). Is it reachable, and which elbow solution would you prefer if there's a wall at x = 0.6?

Possible answer: the distance is √(0.2² + 0.65²) ≈ 0.68 m, within 0.1–0.7 m, so it's reachable, near the outer edge (so close to a singularity). Compute both solutions with the IK function and use FK to find the elbow joint's position for each (l₁ cos θ₁, l₁ sin θ₁); choose the solution whose elbow stays away from x = 0.6, check joint limits, and in practice let MoveIt plan with the wall in its collision scene.

## Summary

- Forward kinematics maps joint angles to the gripper pose; inverse kinematics finds joint angles for a desired pose, often with several or no solutions.
- The workspace limits reachable targets; singularities make some motions infeasible or dangerous.
- MoveIt 2 handles IK, collision-aware planning and execution for real arms in ROS 2.

## Key terms

- **Forward kinematics:** Computing the end-effector pose from joint angles.
- **Inverse kinematics:** Computing joint angles for a desired end-effector pose.
- **Workspace:** The set of reachable positions.
- **Singularity:** A configuration where the arm loses the ability to move in some directions.
- **Jacobian:** The matrix relating joint velocities to end-effector velocities.
