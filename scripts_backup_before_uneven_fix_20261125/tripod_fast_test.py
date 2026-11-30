import rclpy
import time
from rclpy.action import ActionClient
from control_msgs.action import FollowJointTrajectory
from trajectory_msgs.msg import JointTrajectoryPoint
from builtin_interfaces.msg import Duration

rclpy.init()
node = rclpy.create_node("agro_tripod_test")

client = ActionClient(
    node, FollowJointTrajectory,
    "/agro_spider_controller/follow_joint_trajectory"
)

joints = [
    f"leg_{i}_{part}_joint"
    for i in range(1, 7)
    for part in ("coxa", "femur", "tibia")
]

def move(positions, seconds=4):
    goal = FollowJointTrajectory.Goal()
    goal.trajectory.joint_names = joints

    point = JointTrajectoryPoint()
    point.positions = positions
    point.time_from_start = Duration(sec=seconds)
    goal.trajectory.points = [point]

    future = client.send_goal_async(goal)
    rclpy.spin_until_future_complete(node, future)
    handle = future.result()

    if not handle or not handle.accepted:
        raise RuntimeError("Trajectory rejected")

    result_future = handle.get_result_async()
    rclpy.spin_until_future_complete(node, result_future)
    result = result_future.result()

    print("Action status:", result.status)
    print("Error code:", result.result.error_code)

    if result.status != 4 or result.result.error_code != 0:
        raise RuntimeError("Trajectory failed")

try:
    if not client.wait_for_server(timeout_sec=10):
        raise RuntimeError("Controller unavailable")

    neutral = [0.0] * 18

    print("1. Preparing neutral posture", flush=True)
    move(neutral)

    tripod_a = [0.0] * 18

    for leg in (1, 3, 5):
        index = (leg - 1) * 3
        tripod_a[index + 1] = -0.15
        tripod_a[index + 2] = 0.15

    print("2. Moving Tripod A", flush=True)
    move(tripod_a)

    print("HOLDING TRIPOD A - OBSERVE GAZEBO", flush=True)
    time.sleep(3)
    print("3. Returning to neutral", flush=True)
    move(neutral)

    print("Tripod A test completed", flush=True)

finally:
    node.destroy_node()
    rclpy.shutdown()
