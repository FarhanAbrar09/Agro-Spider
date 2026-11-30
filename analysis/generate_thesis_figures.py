import csv
import math
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path("experiments")
OUT = Path("analysis/figures")
OUT.mkdir(parents=True, exist_ok=True)

def load_numeric(path, fields):
    result = {key: [] for key in fields}

    with path.open(newline="") as f:
        reader = csv.DictReader(f)

        for row in reader:
            try:
                values = [float(row[k]) for k in fields]

                if all(math.isfinite(v) for v in values):
                    for k, v in zip(fields, values):
                        result[k].append(v)
            except (KeyError, ValueError, TypeError):
                continue

    return {k: np.asarray(v) for k, v in result.items()}

def save(name):
    plt.tight_layout()
    plt.savefig(OUT / name, dpi=300, bbox_inches="tight")
    plt.close()
    print("Saved:", name)

position_files = sorted(ROOT.glob("flat_tripod_optimized_*.csv"))
imu_files = sorted(ROOT.glob("imu_flat_tripod_optimized_*.csv"))

if not position_files or not imu_files:
    raise SystemExit("Optimized Tripod CSV files not found.")

position_file = position_files[-1]
imu_file = imu_files[-1]

print("Position:", position_file.name)
print("IMU:", imu_file.name)

p = load_numeric(
    position_file,
    ["sim_time", "x", "y", "z", "roll_deg", "pitch_deg"]
)

imu = load_numeric(
    imu_file,
    ["sim_time", "gyro_x", "gyro_y", "gyro_z"]
)

t = p["sim_time"] - p["sim_time"][0]
ti = imu["sim_time"] - imu["sim_time"][0]

# FIGURE 1: Forward displacement
plt.figure(figsize=(8, 4.5))
plt.plot(t, p["x"] - p["x"][0], linewidth=2)
plt.xlabel("Simulation time (s)")
plt.ylabel("Forward displacement (m)")
plt.title("Optimized Tripod: Forward Displacement")
plt.grid(alpha=0.25)
save("01_tripod_forward_displacement.png")

# FIGURE 2: Lateral drift
plt.figure(figsize=(8, 4.5))
plt.plot(t, p["y"] - p["y"][0], linewidth=2)
plt.xlabel("Simulation time (s)")
plt.ylabel("Lateral displacement (m)")
plt.title("Optimized Tripod: Lateral Drift")
plt.grid(alpha=0.25)
save("02_tripod_lateral_drift.png")

# FIGURE 3: XY trajectory
plt.figure(figsize=(6.5, 6))
plt.plot(p["x"], p["y"], linewidth=2)
plt.scatter(p["x"][0], p["y"][0], label="Start", s=55)
plt.scatter(p["x"][-1], p["y"][-1], label="End", s=55)
plt.xlabel("X position (m)")
plt.ylabel("Y position (m)")
plt.title("Optimized Tripod: Ground Trajectory")
plt.axis("equal")
plt.legend()
plt.grid(alpha=0.25)
save("03_tripod_xy_trajectory.png")

# FIGURE 4: Roll and pitch
plt.figure(figsize=(8, 4.5))
plt.plot(t, p["roll_deg"], label="Roll", linewidth=1.6)
plt.plot(t, p["pitch_deg"], label="Pitch", linewidth=1.6)
plt.xlabel("Simulation time (s)")
plt.ylabel("Body orientation (degrees)")
plt.title("Optimized Tripod: Body Orientation")
plt.legend()
plt.grid(alpha=0.25)
save("04_tripod_roll_pitch.png")

# FIGURE 5: IMU angular velocity
plt.figure(figsize=(8, 4.5))
for key, label in [
    ("gyro_x", "X"),
    ("gyro_y", "Y"),
    ("gyro_z", "Z")
]:
    plt.plot(ti, imu[key], label=label, linewidth=1)

plt.xlabel("Simulation time (s)")
plt.ylabel("Angular velocity (rad/s)")
plt.title("Optimized Tripod: IMU Angular Velocity")
plt.legend()
plt.grid(alpha=0.25)
save("05_tripod_imu_angular_velocity.png")

# FIGURE 6: Preliminary comparison
metrics = Path("analysis/gait_metrics_preliminary.csv")

with metrics.open(newline="") as f:
    rows = list(csv.DictReader(f))

names = [r["experiment"] for r in rows]
dx = [float(r["forward_dx_m"]) for r in rows]

plt.figure(figsize=(9, 5))
plt.barh(names, dx)
plt.xlabel("Forward displacement (m)")
plt.title("Preliminary Gait Displacement Comparison")
plt.grid(axis="x", alpha=0.25)
save("06_preliminary_gait_comparison.png")

print("\nALL SIX FIGURES GENERATED")
