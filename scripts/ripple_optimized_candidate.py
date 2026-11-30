import time
import threading
import rclpy
from rclpy.action import ActionClient
from control_msgs.action import FollowJointTrajectory
from trajectory_msgs.msg import JointTrajectoryPoint
from builtin_interfaces.msg import Duration
from gz.transport13 import Node
from gz.msgs10.pose_v_pb2 import Pose_V

rclpy.init()
node = rclpy.create_node("fixed_tripod_gait")
client = ActionClient(
    node, FollowJointTrajectory,
    "/agro_spider_controller/follow_joint_trajectory")

joints = [f"leg_{i}_{p}_joint"
          for i in range(1, 7)
          for p in ("coxa", "femur", "tibia")]

A = (1, 3, 5)
B = (2, 4, 6)
signs = {1:-0.6, 2:-1.0, 3:-0.6, 4:0.6, 5:1.0, 6:0.6}
q = [0.0] * 18
lock = threading.Lock()
body = None

def pose_callback(msg):
    global body
    for p in msg.pose:
        if p.name == "agro_spider":
            with lock:
                body = (p.position.x, p.position.y,
                        p.position.z)
            break

gz_node = Node()
gz_node.subscribe(
    Pose_V, "/world/flat_field/pose/info", pose_callback)

def snapshot():
    with lock:
        return body

def move(label):
    goal = FollowJointTrajectory.Goal()
    goal.trajectory.joint_names = joints
    point = JointTrajectoryPoint()
    point.positions = q.copy()
    point.time_from_start = Duration(
        sec=1, nanosec=0)
    goal.trajectory.points = [point]

    print(label, flush=True)
    f = client.send_goal_async(goal)
    rclpy.spin_until_future_complete(node, f)
    handle = f.result()

    if not handle or not handle.accepted:
        raise RuntimeError("Goal rejected")

    f = handle.get_result_async()
    rclpy.spin_until_future_complete(node, f)
    result = f.result()
    if result.status != 4 or result.result.error_code != 0:
        raise RuntimeError("Motion failed")

def lift(group):
    for leg in group:
        k = (leg-1)*3
        q[k+1] = -0.12
        q[k+2] = 0.12

def lower(group):
    for leg in group:
        k = (leg-1)*3
        q[k+1] = 0.0
        q[k+2] = 0.0

def swing(group, forward):
    for leg in group:
        k = (leg-1)*3
        q[k] = signs[leg]*0.14 if forward else 0.0

try:
    if not client.wait_for_server(timeout_sec=10):
        raise RuntimeError("Controller unavailable")

    move("Neutral posture")
    time.sleep(1)
    start = snapshot()

    for cycle_number in range(1, 4):
        print("RIPPLE CYCLE", cycle_number, flush=True)
        previous = None

        for group in ((1, 4), (2, 5), (3, 6)):
            lift(group)
            if previous is not None:
                swing(previous, False)
            move(f"Lift ripple pair {group}")

            swing(group, True)

            # Backward stance stroke for supporting legs
            for support_leg in range(1, 7):
                if support_leg not in group:
                    k = (support_leg - 1) * 3
                    q[k] = -signs[support_leg] * 0.06

            move(f"Swing ripple pair {group} + stance push")

            lower(group)
            move(f"Lower ripple pair {group}")
            previous = group

        swing(previous, False)
        move("Return final ripple pair")
        time.sleep(0.3)
    end = snapshot()

    print("CYCLE COMPLETED")
    if start is not None and end is not None:
        print("Start:", start)
        print("End:", end)
        print("Delta X:", round(end[0]-start[0], 5), "m")
        print("Delta Y:", round(end[1]-start[1], 5), "m")
        print("Delta Z:", round(end[2]-start[2], 5), "m")
    else:
        print("Body pose unavailable")

finally:
    node.destroy_node()
    rclpy.shutdown()
