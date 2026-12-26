---
title: Launch files, tools and simulation
module: 2
position: 3
minutes: 40
objectives:
  - Start systems with launch files
  - Inspect and record with ROS tools
  - Simulate robots in Gazebo
skills: [ros2-development]
sources:
  - title: "ROS 2 documentation: Launch"
    url: https://docs.ros.org/en/jazzy/Tutorials/Intermediate/Launch/Launch-Main.html
  - title: "ROS 2 documentation: Recording and playing back data (ros2 bag)"
    url: https://docs.ros.org/en/jazzy/Tutorials/Beginner-CLI-Tools/Recording-And-Playing-Back-Data/Recording-And-Playing-Back-Data.html
  - title: "Gazebo documentation"
    url: https://gazebosim.org/docs
---

## Why this matters

A working robot is a system of many nodes with parameters, remappings and the right startup order. Starting them by hand in ten terminals doesn't scale. **Launch files** start the whole system reproducibly; **command-line tools**, **RViz** and **rqt** let you see what's happening; **ros2 bag** records data so you can replay a failure at your desk; and **simulation** (Gazebo) lets you test before touching hardware. These tools are what make ROS 2 development fast.

## Launch files

A Python launch file describes nodes, parameters and includes (shown, not run here):

```text
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

def generate_launch_description():
    use_sim = LaunchConfiguration("use_sim_time")
    return LaunchDescription([
        DeclareLaunchArgument("use_sim_time", default_value="false"),
        Node(package="my_robot_driver", executable="lidar_driver", parameters=[{"frame_id": "laser"}]),
        Node(package="my_robot_control", executable="safety_stop",
             parameters=["config/robot.yaml", {"use_sim_time": use_sim}],
             remappings=[("/cmd_vel", "/cmd_vel_safe")]),
        Node(package="robot_state_publisher", executable="robot_state_publisher",
             parameters=[{"robot_description": open("urdf/robot.urdf").read(), "use_sim_time": use_sim}]),
    ])
```

Run it with `ros2 launch my_robot_bringup robot.launch.py use_sim_time:=true`. Launch files can also be written in XML or YAML.

## Tools you'll use daily

```text
ros2 node list                         # which nodes are running
ros2 topic list -t                     # topics with their types
ros2 topic echo /odom --once           # print one message
ros2 topic hz /scan                    # measured publishing rate
ros2 topic info /scan --verbose        # publishers, subscribers and their QoS
ros2 service call /enable_motors example_interfaces/srv/SetBool "{data: true}"
ros2 action send_goal /navigate_to_pose nav2_msgs/action/NavigateToPose "{pose: ...}" --feedback
ros2 param list /safety_stop
ros2 run tf2_tools view_frames         # draw the TF tree
ros2 bag record -o run_42 /scan /odom /tf /cmd_vel
ros2 bag play run_42 --rate 0.5        # replay at half speed
ros2 doctor                            # check the setup
```

**RViz** visualises robot models, TF frames, laser scans, point clouds, maps and paths; **rqt_graph** shows the node/topic graph.

## Recording and replaying, the idea

ros2 bag stores timestamped messages (in SQLite or MCAP files) so a run can be replayed exactly. The example records simulated scan and odometry messages with timestamps, then replays them at double speed, preserving their order and relative timing, which is what lets you debug a failure that happened on the robot:

```python
import json, sqlite3, tempfile, os, time
db = sqlite3.connect(os.path.join(tempfile.mkdtemp(), "run_42.db3"))
db.execute("CREATE TABLE messages (t REAL, topic TEXT, data TEXT)")
t0 = 1000.0
for i in range(20):                                               # record: 10 Hz scans, 20 Hz odometry for one second
    if i % 2 == 0: db.execute("INSERT INTO messages VALUES (?,?,?)", (t0 + i * 0.05, "/scan", json.dumps({"closest": round(2.0 - i * 0.08, 2)})))
    db.execute("INSERT INTO messages VALUES (?,?,?)", (t0 + i * 0.05, "/odom", json.dumps({"x": round(i * 0.025, 3)})))
print(db.execute("SELECT topic, COUNT(*) FROM messages GROUP BY topic").fetchall())
def play(rate=1.0, on_msg=print):
    rows = db.execute("SELECT t, topic, data FROM messages ORDER BY t").fetchall()
    start_wall, start_bag = time.perf_counter(), rows[0][0]
    for t, topic, data in rows:
        delay = (t - start_bag) / rate - (time.perf_counter() - start_wall)
        if delay > 0: time.sleep(delay)
        on_msg(topic, json.loads(data))
    return time.perf_counter() - start_wall
alarms = []
elapsed = play(rate=2.0, on_msg=lambda topic, m: alarms.append(m["closest"]) if topic == "/scan" and m["closest"] < 1.4 else None)
print(f"replayed 1.0 s of data in {elapsed:.2f} s; scans closer than 1.4 m: {alarms}")
```

```text
[('/odom', 20), ('/scan', 10)]
replayed 1.0 s of data in 0.48 s; scans closer than 1.4 m: [1.36, 1.2, 1.04, 0.88, 0.72, 0.56]
```

Replaying recorded data through a new version of the obstacle detector shows exactly which scans would have triggered it, a powerful way to regression-test perception code against real runs.

## Simulation

**Gazebo** simulates physics, sensors (lidar, cameras, IMU) and robot models described in URDF/SDF, and connects to ROS 2 through `ros_gz` bridges; nodes use simulated time (`use_sim_time: true`). Other simulators: Webots, NVIDIA Isaac Sim, O3DE. Use simulation for development, integration tests in CI and dangerous scenarios, but validate on hardware: friction, sensor noise, latency and lighting are never exactly right in simulation.

## Common mistakes

- **Mixing simulated and wall-clock time** (`use_sim_time` set for some nodes only).
- **Not recording data** when a failure happens on the robot.
- **Launch files with hard-coded paths** instead of package share directories.
- **Debugging without visualisation** in RViz.
- **Trusting simulation results** without hardware tests.

## Try it

Your robot occasionally stops for no reason in the warehouse, about once a day. How do you use ROS 2 tools to find the cause?

Possible answer: record a rolling bag on the robot (`ros2 bag record` with key topics: /scan, /odom, /tf, /cmd_vel, safety and planner topics; split and keep the last hour) and save it when a stop happens; replay it at the desk in RViz to see the scan and costmap at that moment; check `ros2 topic hz` logs for dropped sensor rates; inspect safety node logs; then reproduce the situation in simulation or by replaying the bag through the modified node.

## Summary

- Launch files start complete systems with parameters, remappings and arguments.
- ros2 CLI tools, RViz and rqt inspect nodes, topics, services, actions, parameters and TF; ros2 bag records and replays runs.
- Gazebo and other simulators speed development and testing, but hardware validation remains essential.

## Key terms

- **Launch file:** A description of nodes and settings to start together.
- **Remapping:** Renaming a node's topic or service at launch.
- **ros2 bag:** Tool to record and replay ROS 2 messages.
- **RViz:** The ROS 3D visualisation tool.
- **Simulated time:** A clock driven by the simulator instead of the wall clock.
