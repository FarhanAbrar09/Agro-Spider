import csv
import math
from pathlib import Path

from collections import Counter

def select_gait(tilt, gyro):
    if tilt >= 12 or gyro >= 1.20:
        return "HOLD"
    if tilt >= 5 or gyro >= 0.55:
        return "WAVE"
    if tilt >= 2 or gyro >= 0.25:
        return "RIPPLE"
    return "TRIPOD"

files = sorted(
    Path("experiments").glob("imu_flat_tripod_optimized_*.csv")
)

if not files:
    raise SystemExit("No optimized Tripod IMU file found")

source = files[-1]

decisions = []
records = []

with source.open(newline="") as f:
    for row in csv.DictReader(f):
        try:
            roll = float(row["roll_deg"])
            pitch = float(row["pitch_deg"])
            gx = float(row["gyro_x"])
            gy = float(row["gyro_y"])
            gz = float(row["gyro_z"])
            t = float(row["sim_time"])

            if not all(map(math.isfinite,
                           (roll, pitch, gx, gy, gz, t))):
                continue

            tilt = max(abs(roll), abs(pitch))
            gyro = math.sqrt(gx*gx + gy*gy + gz*gz)

            gait = select_gait(tilt, gyro)
            decisions.append(gait)

            records.append({
                "sim_time": t,
                "tilt_deg": round(tilt, 5),
                "gyro_rad_s": round(gyro, 5),
                "selected_gait": gait
            })

        except (KeyError, ValueError, TypeError):
            continue

output = Path("analysis/adaptive/replay_decisions.csv")
output.parent.mkdir(parents=True, exist_ok=True)

with output.open("w", newline="") as f:
    writer = csv.DictWriter(
        f,
        fieldnames=[
            "sim_time", "tilt_deg",
            "gyro_rad_s", "selected_gait"
        ]
    )
    writer.writeheader()
    writer.writerows(records)

counts = Counter(decisions)

print("===== ADAPTIVE REPLAY RESULTS =====")
print("Source:", source.name)
print("Valid samples:", len(decisions))

for gait in ("TRIPOD", "RIPPLE", "WAVE", "HOLD"):
    count = counts[gait]
    percentage = (
        100 * count / len(decisions)
        if decisions else 0
    )
    print(
        gait,
        "| samples:", count,
        "| percentage:", round(percentage, 2)
    )

print("\nSaved:", output)
