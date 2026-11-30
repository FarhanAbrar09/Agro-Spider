import csv
import time
from pathlib import Path
from gz.transport13 import Node
from gz.msgs10.pose_v_pb2 import Pose_V

output = Path.home() / "agro_spider_ws/scripts/agro_pose_log.csv"

fields = [
    "sim_sec", "sim_nsec",
    "body_x", "body_y", "body_z",
    "body_qx", "body_qy", "body_qz", "body_qw",
    "tibia_x", "tibia_y", "tibia_z",
    "tibia_qx", "tibia_qy", "tibia_qz", "tibia_qw"
]

file = open(output, "w", newline="")
writer = csv.writer(file)
writer.writerow(fields)

count = 0
last_time = 0

def callback(msg):
    global count, last_time

    now = time.monotonic()
    if now - last_time < 0.1:
        return

    poses = {pose.name: pose for pose in msg.pose}

    if "agro_spider" not in poses or "leg_1_tibia" not in poses:
        return

    body = poses["agro_spider"]
    tibia = poses["leg_1_tibia"]

    def values(p):
        return [
            p.position.x, p.position.y, p.position.z,
            p.orientation.x, p.orientation.y,
            p.orientation.z, p.orientation.w
        ]

    stamp = msg.header.stamp

    writer.writerow([
        stamp.sec, stamp.nsec,
        *values(body), *values(tibia)
    ])

    file.flush()
    count += 1
    last_time = now

node = Node()
node.subscribe(Pose_V, "/world/empty/pose/info", callback)

print("Recording Agro-Spider poses for 10 seconds...", flush=True)

try:
    time.sleep(10)
finally:
    file.close()

print("Rows recorded:", count)
print("Saved to:", output)
