import csv
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

source = Path("analysis/adaptive/replay_decisions.csv")

with source.open(newline="") as f:
    rows = list(csv.DictReader(f))

if not rows:
    raise SystemExit("No replay data found")

t = np.array([float(r["sim_time"]) for r in rows])
tilt = np.array([float(r["tilt_deg"]) for r in rows])
gyro = np.array([float(r["gyro_rad_s"]) for r in rows])

mapping = {
    "TRIPOD": 0,
    "RIPPLE": 1,
    "WAVE": 2,
    "HOLD": 3
}

gait = np.array([
    mapping[r["selected_gait"]] for r in rows
])

t = t - t[0]

fig, axes = plt.subplots(
    3, 1,
    figsize=(11, 9),
    sharex=True,
    gridspec_kw={"height_ratios": [2, 2, 1.3]}
)

axes[0].plot(t, tilt, linewidth=1.5)
axes[0].axhline(2, linestyle="--", label="Ripple threshold")
axes[0].axhline(5, linestyle=":", label="Wave threshold")
axes[0].set_ylabel("Absolute tilt (degrees)")
axes[0].set_title("IMU-Based Adaptive Gait Selection")
axes[0].legend()
axes[0].grid(alpha=0.25)

axes[1].plot(t, gyro, linewidth=1.3)
axes[1].axhline(0.25, linestyle="--", label="Ripple threshold")
axes[1].axhline(0.55, linestyle=":", label="Wave threshold")
axes[1].set_ylabel("Angular speed (rad/s)")
axes[1].legend()
axes[1].grid(alpha=0.25)

axes[2].step(t, gait, where="post", linewidth=1.5)
axes[2].set_yticks([0, 1, 2, 3])
axes[2].set_yticklabels(["Tripod", "Ripple", "Wave", "HOLD"])
axes[2].set_ylim(-0.5, 3.5)
axes[2].set_ylabel("Selected gait")
axes[2].set_xlabel("Simulation time (s)")
axes[2].grid(alpha=0.25)

fig.suptitle(
    "Offline Replay of Recorded IMU Measurements",
    fontsize=14,
    fontweight="bold"
)

plt.tight_layout()

output = Path(
    "analysis/figures/07_adaptive_gait_selection.png"
)
output.parent.mkdir(parents=True, exist_ok=True)

plt.savefig(output, dpi=300, bbox_inches="tight")
plt.close()

print("ADAPTIVE VALIDATION FIGURE SAVED")
print(output)
