import csv
import math
import statistics
from pathlib import Path

ROOT = Path("experiments")
PAIRS = Path("analysis/final_pair_check.csv")
OUT = Path("analysis/gait_metrics_preliminary.csv")

def load_window(filename, start, end):
    result = []
    with (ROOT / filename).open(newline="") as f:
        for row in csv.DictReader(f):
            try:
                t = float(row["sim_time"])
                if start <= t <= end:
                    result.append(row)
            except (ValueError, KeyError, TypeError):
                pass
    return result

def values(rows, key):
    result = []
    for row in rows:
        try:
            v = float(row[key])
            if math.isfinite(v):
                result.append(v)
        except (KeyError, ValueError, TypeError):
            pass
    return result

def stdev(data):
    return statistics.stdev(data) if len(data) > 1 else None

def fmt(value):
    return round(value, 5) if value is not None else ""

results = []

with PAIRS.open(newline="") as f:
    pairs = list(csv.DictReader(f))

for pair in pairs:
    start = float(pair["overlap_start_s"])
    end = float(pair["overlap_end_s"])

    pos = load_window(pair["position_file"], start, end)
    imu = load_window(pair["imu_file"], start, end)

    if len(pos) < 2 or len(imu) < 2:
        print(pair["experiment"], "SKIPPED: insufficient samples")
        continue

    x = values(pos, "x")
    y = values(pos, "y")
    z = values(pos, "z")
    t = values(pos, "sim_time")

    if not all(len(v) == len(pos) for v in (x,y,z,t)):
        print(pair["experiment"], "SKIPPED: incomplete position data")
        continue

    duration = t[-1] - t[0]

    if duration <= 0:
        continue

    dx = x[-1] - x[0]
    dy = y[-1] - y[0]
    dz = z[-1] - z[0]

    roll = values(pos, "roll_deg")
    pitch = values(pos, "pitch_deg")

    accel = []
    for row in imu:
        try:
            ax = float(row["accel_x"])
            ay = float(row["accel_y"])
            az = float(row["accel_z"])
            accel.append(math.sqrt(ax*ax + ay*ay + az*az))
        except (KeyError, ValueError, TypeError):
            pass

    results.append({
        "experiment": pair["experiment"],
        "duration_s": fmt(duration),
        "position_samples": len(pos),
        "imu_samples": len(imu),
        "forward_dx_m": fmt(dx),
        "lateral_dy_m": fmt(dy),
        "vertical_dz_m": fmt(dz),
        "avg_forward_speed_m_s": fmt(dx/duration),
        "roll_std_deg": fmt(stdev(roll)),
        "pitch_std_deg": fmt(stdev(pitch)),
        "acceleration_std_m_s2": fmt(stdev(accel)),
        "validation_status": "PROVISIONAL_OVERLAP"
    })

if results:
    with OUT.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=results[0].keys())
        writer.writeheader()
        writer.writerows(results)

print("\n===== PRELIMINARY GAIT METRICS =====")

for row in results:
    print(
        row["experiment"],
        "| DX:", row["forward_dx_m"],
        "| DY:", row["lateral_dy_m"],
        "| Speed:", row["avg_forward_speed_m_s"],
        "| Roll SD:", row["roll_std_deg"],
        "| Pitch SD:", row["pitch_std_deg"]
    )

print("\nSaved:", OUT)
