import csv
import time
import threading
import statistics
from datetime import datetime
from pathlib import Path

import rclpy
from rclpy.action import ActionClient
from control_msgs.action import FollowJointTrajectory
from trajectory_msgs.msg import JointTrajectoryPoint
from builtin_interfaces.msg import Duration
from gz.transport13 import Node
from gz.msgs10.pose_v_pb2 import Pose_V

folder = Path.home() / "agro_spider_ws/experiments"
folder.mkdir(exist_ok=True)
output = folder / ("foot_test_" + datetime.now().strftime("%Y%m%d_%H%M%S") + ".csv")

lock = threading.Lock()
rows = []
stage = "initializing"

def rotate(q, v):
    x, y, z, w = q
    norm = (x*x + y*y + z*z + w*w)**0.5
    x, y, z, w = [a/norm for a in (x,y,z,w)]
    ux, uy, uz = x, y, z
    vx, vy, vz = v
    cx = uy*vz - uz*vy
    cy = uz*vx - ux*vz
    cz = ux*vy - uy*vx
    dx = uy*cz - uz*cy
    dy = uz*cx - ux*cz
    dz = ux*cy - uy*cx
    return [vx+2*w*cx+2*dx,
            vy+2*w*cy+2*dy,
            vz+2*w*cz+2*dz]

def pos(p):
    return [p.position.x, p.position.y, p.position.z]

def quat(p):
    return [p.orientation.x, p.orientation.y,
            p.orientation.z, p.orientation.w]

def callback(msg):
    poses = {p.name:p for p in msg.pose}
    if "agro_spider" not in poses or "leg_1_tibia" not in poses:
        return

    body = poses["agro_spider"]
    tibia = poses["leg_1_tibia"]

    offset = rotate(quat(tibia), [0.24, 0, 0])
    foot_model = [a+b for a,b in zip(pos(tibia),offset)]
    foot_world = [a+b for a,b in zip(
        pos(body),rotate(quat(body),foot_model))]

    with lock:
        rows.append([
            stage, msg.header.stamp.sec,
            msg.header.stamp.nsec,
            *pos(body), *pos(tibia),
            foot_model[2], foot_world[2]
        ])

gz_node = Node()
gz_node.subscribe(Pose_V, "/world/empty/pose/info", callback)

rclpy.init()
ros_node = rclpy.create_node("agro_foot_experiment")
client = ActionClient(
    ros_node, FollowJointTrajectory,
    "/agro_spider_controller/follow_joint_trajectory")

joints = [f"leg_{i}_{part}_joint"
          for i in range(1,7)
          for part in ("coxa","femur","tibia")]

def move(femur, tibia):
    goal = FollowJointTrajectory.Goal()
    goal.trajectory.joint_names = joints
    values = [0.0]*18
    values[1] = femur
    values[2] = tibia

    point = JointTrajectoryPoint()
    point.positions = values
    point.time_from_start = Duration(sec=4)
    goal.trajectory.points = [point]

    future = client.send_goal_async(goal)
    rclpy.spin_until_future_complete(ros_node,future)
    handle = future.result()

    if not handle or not handle.accepted:
        raise RuntimeError("Trajectory goal rejected")

    future = handle.get_result_async()
    rclpy.spin_until_future_complete(ros_node,future)
    result = future.result()

    print("Action status:",result.status,
          "Error code:",result.result.error_code,
          flush=True)

    if result.status != 4 or result.result.error_code != 0:
        raise RuntimeError("Trajectory did not succeed")

try:
    if not client.wait_for_server(timeout_sec=10):
        raise RuntimeError("Controller action server unavailable")

    print("1. Setting neutral joint positions",flush=True)
    stage = "neutralizing"
    move(0.0,0.0)

    stage = "baseline"
    time.sleep(2)

    print("2. Testing Leg 1 movement",flush=True)
    stage = "moving"
    move(0.05,-0.05)

    stage = "test_position"
    time.sleep(2)

    print("3. Returning to neutral",flush=True)
    stage = "returning"
    move(0.0,0.0)

    stage = "recovered"
    time.sleep(2)

finally:
    with lock:
        saved = list(rows)

    with open(output,"w",newline="") as f:
        writer = csv.writer(f)
        writer.writerow([
            "stage","sim_sec","sim_nsec",
            "body_x","body_y","body_z",
            "tibia_x","tibia_y","tibia_z",
            "estimated_foot_model_z",
            "estimated_foot_world_z"
        ])
        writer.writerows(saved)

    print("CSV saved:",output)
    print("Total samples:",len(saved))

    for name in ("baseline","test_position","recovered"):
        selected = [r for r in saved if r[0]==name]
        if selected:
            z = statistics.median(r[9] for r in selected)
            print(name,"foot relative Z:",round(z,6),"m")

    ros_node.destroy_node()
    rclpy.shutdown()

