import csv
import math
import time
import threading
from pathlib import Path
from datetime import datetime
from gz.transport13 import Node
from gz.msgs10.pose_v_pb2 import Pose_V

folder = Path.home() / "agro_spider_ws/experiments"
folder.mkdir(exist_ok=True)

filename = folder / (
    "flat_tripod_optimized_" +
    datetime.now().strftime("%Y%m%d_%H%M%S") +
    ".csv"
)

lock = threading.Lock()
samples = 0
last_time = None
first_pose = None

f = open(filename, "w", newline="")
writer = csv.writer(f)
writer.writerow([
    "sim_time", "x", "y", "z",
    "roll_deg", "pitch_deg", "yaw_deg",
    "delta_x", "delta_y"
])

def callback(msg):
    global samples, last_time, first_pose

    stamp = msg.header.stamp
    sim_time = stamp.sec + stamp.nsec * 1e-9

    with lock:
        if last_time is not None and sim_time - last_time < 0.05:
            return

        for p in msg.pose:
            if p.name != "agro_spider":
                continue

            x, y, z = p.position.x, p.position.y, p.position.z
            q = p.orientation
            qx, qy, qz, qw = q.x, q.y, q.z, q.w

            n = math.sqrt(qx*qx+qy*qy+qz*qz+qw*qw)
            if n == 0:
                return
            qx, qy, qz, qw = [v/n for v in (qx,qy,qz,qw)]

            roll = math.atan2(
                2*(qw*qx+qy*qz),
                1-2*(qx*qx+qy*qy)
            )
            pitch = math.asin(max(-1,min(
                1, 2*(qw*qy-qz*qx)
            )))
            yaw = math.atan2(
                2*(qw*qz+qx*qy),
                1-2*(qy*qy+qz*qz)
            )

            if first_pose is None:
                first_pose = (x,y)

            writer.writerow([
                sim_time,x,y,z,
                math.degrees(roll),
                math.degrees(pitch),
                math.degrees(yaw),
                x-first_pose[0],
                y-first_pose[1]
            ])
            samples += 1
            last_time = sim_time
            break

node = Node()
node.subscribe(Pose_V, "/world/flat_field/pose/info", callback)

print("Recording gait data. Press Ctrl+C to stop.", flush=True)

try:
    while True:
        time.sleep(0.2)
except KeyboardInterrupt:
    pass
finally:
    with lock:
        f.close()
    print("Samples recorded:", samples)
    print("Saved:", filename)
