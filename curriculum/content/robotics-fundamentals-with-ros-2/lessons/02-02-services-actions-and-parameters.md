---
title: Services, actions and parameters
module: 2
position: 2
minutes: 40
objectives:
  - Use services for requests
  - Use actions for long tasks
  - Configure nodes with parameters
skills: [ros2-development]
sources:
  - title: "ROS 2 documentation: Understanding services"
    url: https://docs.ros.org/en/jazzy/Tutorials/Beginner-CLI-Tools/Understanding-ROS2-Services/Understanding-ROS2-Services.html
  - title: "ROS 2 documentation: Understanding actions"
    url: https://docs.ros.org/en/jazzy/Tutorials/Beginner-CLI-Tools/Understanding-ROS2-Actions/Understanding-ROS2-Actions.html
  - title: "ROS 2 documentation: Understanding parameters"
    url: https://docs.ros.org/en/jazzy/Tutorials/Beginner-CLI-Tools/Understanding-ROS2-Parameters/Understanding-ROS2-Parameters.html
---

## Why this matters

Topics are ideal for continuous streams, but robots also need **requests with answers** ("is the gripper calibrated?", "save the map") and **long-running tasks** with progress and cancellation ("navigate to the loading dock", "pick the box"). ROS 2 provides **services** and **actions** for these, plus **parameters** to configure nodes (speeds, thresholds, frame names) without changing code. Choosing the right mechanism keeps a robot system responsive and understandable.

## Three ways to communicate

| Mechanism | Pattern | Use for | Example |
|---|---|---|---|
| Topic | Many-to-many stream | Sensor data, state, commands | `/scan`, `/odom`, `/cmd_vel` |
| Service | Request → single response | Quick queries and triggers | `/clear_costmap`, `/set_mode` |
| Action | Goal → feedback stream → result, cancellable | Tasks taking seconds or minutes | `/navigate_to_pose`, `/follow_joint_trajectory` |

Services should answer quickly; a service that blocks for 30 seconds freezes its caller. Actions are built from topics and services under the hood: a goal service, a cancel service, a feedback topic, a status topic and a result service.

## Actions with feedback and cancellation

In ROS 2, an action client sends a goal such as `NavigateToPose` and receives feedback (distance remaining) while the server works. The example models the same pattern in plain Python with a thread: the server moves a robot towards a goal and reports progress, and the client cancels when a new priority order arrives:

```python
import threading, time, math
class NavigateToPoseServer:
    def __init__(self): self.cancel_requested = threading.Event()
    def execute(self, goal, feedback_cb, speed=1.0, dt=0.05):
        x, y = 0.0, 0.0
        while True:
            dist = math.hypot(goal[0] - x, goal[1] - y)
            if self.cancel_requested.is_set(): return {"status": "CANCELED", "final_pose": (round(x, 2), round(y, 2))}
            if dist < 0.05: return {"status": "SUCCEEDED", "final_pose": (round(x, 2), round(y, 2))}
            step = min(speed * dt, dist); x += step * (goal[0] - x) / dist; y += step * (goal[1] - y) / dist
            feedback_cb({"distance_remaining": round(dist, 2)})
            time.sleep(dt / 10)                                   # simulated time runs 10x faster
server = NavigateToPoseServer(); feedback_log = []; result = {}
def run(goal): result.update(server.execute(goal, feedback_log.append))
t = threading.Thread(target=run, args=((6.0, 8.0),)); t.start()
time.sleep(0.2)                                                   # ...a priority order arrives
server.cancel_requested.set(); t.join()
print(f"feedback messages: {len(feedback_log)}, first {feedback_log[0]}, last {feedback_log[-1]}")
print("result:", result)
server.cancel_requested.clear(); result.clear(); feedback_log.clear()
run((1.0, 1.0)); print(f"second goal: {result} after {len(feedback_log)} feedback messages")
```

```text
feedback messages: 39, first {'distance_remaining': 10.0}, last {'distance_remaining': 8.1}
result: {'status': 'CANCELED', 'final_pose': (1.17, 1.56)}
second goal: {'status': 'SUCCEEDED', 'final_pose': (0.99, 0.99)} after 28 feedback messages
```

The client saw progress while the robot moved, could cancel cleanly, and the server reported where the robot stopped. In real ROS 2, `ActionClient.send_goal_async()`, feedback callbacks and `cancel_goal_async()` provide this, and Nav2's navigation action works exactly this way.

A service call is shorter. A client asking an `/enable_motors` service (of the standard `SetBool` type) to switch the motors on:

```text
from example_interfaces.srv import SetBool        # a standard true/false service type
client = node.create_client(SetBool, "/enable_motors")
client.wait_for_service(timeout_sec=2.0)
future = client.call_async(SetBool.Request(data=True))
rclpy.spin_until_future_complete(node, future)
print(future.result().success, future.result().message)
```

## Parameters

Each node can declare parameters (with types, defaults and descriptions) and read them at start-up or react to changes:

```text
self.declare_parameter("max_speed", 0.5)                       # m/s
self.declare_parameter("stop_distance", 0.4)
max_speed = self.get_parameter("max_speed").value
# from the command line:  ros2 param set /safety_stop max_speed 0.3
# from a YAML file:       ros2 run my_pkg safety_stop --ros-args --params-file config/robot.yaml
```

Keep robot-specific values (wheel radius, sensor offsets, speed limits) in YAML parameter files under version control, validate ranges in a parameter callback, and never hard-code them.

## Common mistakes

- **Long-blocking services** instead of actions.
- **Calling a service synchronously inside a callback**, deadlocking the executor.
- **No cancellation handling** in action servers.
- **Hard-coded values** that should be parameters.
- **Changing parameters at runtime** without validating them.

## Try it

For each, choose topic, service or action: (a) battery percentage; (b) "dock to charger"; (c) "reset odometry to zero"; (d) camera images; (e) "move the arm through these 12 waypoints".

Possible answer: (a) topic (continuous state); (b) action (takes time, needs feedback and possible cancellation); (c) service (quick request with confirmation); (d) topic, usually best-effort sensor QoS; (e) action (FollowJointTrajectory, long-running with feedback).

## Summary

- Topics stream data; services handle quick request–response; actions handle long, cancellable tasks with feedback.
- Actions are composed of topics and services; Nav2 and MoveIt use them for navigation and motion.
- Parameters configure nodes from YAML or the command line; validate and version them.

## Key terms

- **Service:** A request–response interface between nodes.
- **Action:** A goal-based interface with feedback, result and cancellation.
- **Goal / feedback / result:** The parts of an action interaction.
- **Parameter:** A named, typed configuration value of a node.
- **Executor:** The ROS 2 component that runs callbacks.
