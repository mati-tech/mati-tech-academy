---
title: Nodes, topics and messages
module: 2
position: 1
minutes: 40
objectives:
  - Explain the ROS 2 computation graph
  - Publish and subscribe to topics
  - Choose quality of service settings
skills: [ros2-development]
sources:
  - title: "ROS 2 documentation: Understanding nodes and topics"
    url: https://docs.ros.org/en/jazzy/Tutorials/Beginner-CLI-Tools/Understanding-ROS2-Topics/Understanding-ROS2-Topics.html
  - title: "ROS 2 documentation: Writing a simple publisher and subscriber (Python)"
    url: https://docs.ros.org/en/jazzy/Tutorials/Beginner-Client-Libraries/Writing-A-Simple-Py-Publisher-And-Subscriber.html
  - title: "ROS 2 documentation: Quality of service settings"
    url: https://docs.ros.org/en/jazzy/Concepts/Intermediate/About-Quality-of-Service-Settings.html
---

## Why this matters

A real robot runs dozens of programs at once: a lidar driver, a camera driver, odometry, localisation, a planner, a controller, a safety monitor, a user interface. ROS 2 lets them run as separate **nodes** that exchange data through named **topics**, so each can be written, tested, replaced and restarted independently, and so a driver written by one company works with a planner written by another. Topics carry the continuous data streams that make up most robot communication.

## The computation graph

- **Node**: a process (or part of one) doing one job, for example `lidar_driver` or `obstacle_detector`.
- **Topic**: a named channel such as `/scan` or `/cmd_vel`, with one message type.
- **Message**: a typed data structure, for example `sensor_msgs/msg/LaserScan` or `geometry_msgs/msg/Twist` (linear and angular velocity).
- **Publish/subscribe**: publishers send messages to a topic; any number of subscribers receive them. Publishers don't know who listens.
- **Discovery**: ROS 2 uses DDS (Data Distribution Service) middleware; nodes on the same network and **domain ID** find each other automatically.

## A ROS 2 publisher and subscriber

With ROS 2 installed, a minimal pair in Python (`rclpy`) looks like this (shown, not run here: this environment has no ROS 2 installation):

```text
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from sensor_msgs.msg import LaserScan

class SafetyStop(Node):
    def __init__(self):
        super().__init__("safety_stop")
        self.pub = self.create_publisher(Twist, "/cmd_vel", 10)
        self.create_subscription(LaserScan, "/scan", self.on_scan, 10)
    def on_scan(self, msg):
        closest = min(r for r in msg.ranges if msg.range_min < r < msg.range_max)
        cmd = Twist()
        cmd.linear.x = 0.0 if closest < 0.5 else 0.2
        self.pub.publish(cmd)

rclpy.init(); rclpy.spin(SafetyStop())
```

Run it with `ros2 run my_pkg safety_stop`, then inspect with `ros2 topic list`, `ros2 topic echo /cmd_vel` and `ros2 topic hz /scan`.

## Publish/subscribe and quality of service, simulated

To see the ideas without ROS, the example implements a tiny topic bus in plain Python with the two ROS 2 reliability policies, sends lidar-like messages over a lossy wireless link, and compares what subscribers receive:

```python
import random, collections
random.seed(1)
class Topic:
    def __init__(self, name): self.name, self.subs = name, []
    def subscribe(self, callback, reliability="reliable", depth=10):
        self.subs.append({"cb": callback, "rel": reliability, "queue": collections.deque(maxlen=depth)})
    def publish(self, msg, loss=0.0):
        for s in self.subs:
            attempts = 1
            while random.random() < loss:                          # the packet was lost on the network
                if s["rel"] == "best_effort": break                # best effort: just drop it
                attempts += 1                                      # reliable: retransmit until delivered
            else:
                s["queue"].append((msg, attempts))
    def spin(self):
        for s in self.subs:
            while s["queue"]: s["cb"](*s["queue"].popleft())
scan = Topic("/scan"); got = collections.defaultdict(list)
scan.subscribe(lambda m, a: got["reliable (planner)"].append((m, a)), "reliable", depth=10)
scan.subscribe(lambda m, a: got["best_effort (display)"].append((m, a)), "best_effort", depth=10)
scan.subscribe(lambda m, a: got["reliable, depth 1 (slow node)"].append((m, a)), "reliable", depth=1)
for seq in range(100):
    scan.publish({"seq": seq, "closest_m": round(random.uniform(0.3, 5), 2)}, loss=0.2)
    if seq % 10 == 9: scan.spin()                                  # subscribers process every 10 messages (busy CPU)
for name, msgs in got.items():
    print(f"{name:30} received {len(msgs):3d} of 100; retransmissions {sum(a - 1 for _, a in msgs):3d}; last seq {msgs[-1][0]['seq']}")
```

```text
reliable (planner)             received 100 of 100; retransmissions  22; last seq 99
best_effort (display)          received  85 of 100; retransmissions   0; last seq 99
reliable, depth 1 (slow node)  received  10 of 100; retransmissions   3; last seq 99
```

The **reliable** subscriber got every message, at the cost of retransmissions (and therefore delay) over the lossy link. **Best effort** lost 15 of the 100 messages, which is fine for a display or high-rate sensor data where only the latest reading matters. The slow node with **queue depth 1** kept only the newest message each time it caught up: "keep last 1" is exactly what you want for control commands, where stale data is worse than missing data. ROS 2 sensor drivers usually publish with the `SensorDataQoS` profile (best effort, small depth); commands and maps often use reliable delivery, and maps use **transient local** durability so late joiners still receive the last map.

## Common mistakes

- **Incompatible QoS** between publisher and subscriber (for example a reliable subscriber to a best-effort publisher), so no data arrives.
- **Huge queues** that deliver stale data.
- **Wrong message types or units** (degrees instead of radians in Twist).
- **One giant node** doing everything.
- **Different ROS domain IDs** on machines that should talk.

## Try it

Your planner subscribes to `/scan` but `ros2 topic echo /scan` shows data while the planner's callback never runs. List likely causes.

Possible answer: QoS mismatch (the driver publishes best effort, the planner subscribes reliable; check with `ros2 topic info /scan --verbose`); the callback never gets executed because the node isn't spinning or the executor is blocked by a long callback; a different topic name or namespace (`/robot1/scan`); the message type differs; or the planner runs in a different ROS domain or network.

## Summary

- ROS 2 systems are graphs of nodes exchanging typed messages over named topics with publish/subscribe.
- Nodes are independent, replaceable and discoverable through DDS within a domain.
- Quality of service (reliability, depth, durability) must suit the data: best effort and small queues for sensors, reliable for commands and maps, transient local for late joiners.

## Key terms

- **Node:** A ROS 2 program unit performing one task.
- **Topic:** A named channel for messages of one type.
- **Message type:** The structure of data on a topic.
- **QoS (quality of service):** Settings controlling delivery reliability, history and durability.
- **DDS:** The middleware ROS 2 uses for discovery and transport.
