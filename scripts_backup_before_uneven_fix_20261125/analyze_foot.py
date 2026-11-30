import csv
import numpy as np
from pathlib import Path

folder = Path.home() / "agro_spider_ws/scripts"
rows = list(csv.DictReader(open(folder / "agro_pose_log.csv")))

def rotate(q, v):
    q = np.array(q, dtype=float)
    q = q / np.linalg.norm(q)
    x, y, z, w = q
    u = np.array([x, y, z])
    return v + 2*w*np.cross(u, v) + 2*np.cross(u, np.cross(u, v))

def foot_position(r):
    def position(prefix):
        return np.array([float(r[f"{prefix}_{a}"])
                         for a in ("x", "y", "z")])

    def quaternion(prefix):
        return [float(r[f"{prefix}_{a}"])
                for a in ("qx", "qy", "qz", "qw")]

    foot_offset = np.array([0.24, 0.0, 0.0])

    foot_model = position("tibia") + rotate(
        quaternion("tibia"), foot_offset)

    return position("body") + rotate(
        quaternion("body"), foot_model)

first = foot_position(rows[0])
last = foot_position(rows[-1])

print("Samples:", len(rows))
print("First estimated foot Z:", round(first[2], 6), "m")
print("Last estimated foot Z:", round(last[2], 6), "m")
print("Estimated Z change:", round(
    1000*(last[2]-first[2]), 4), "mm")
print("Assumption: tibia pose is model-relative")
