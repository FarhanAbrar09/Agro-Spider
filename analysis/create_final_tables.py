import csv
from pathlib import Path

OUT = Path("analysis/final_results")
OUT.mkdir(parents=True, exist_ok=True)

def save_table(filename, rows):
    path = OUT / filename

    with path.open("w", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=list(rows[0].keys())
        )
        writer.writeheader()
        writer.writerows(rows)

    print("Saved:", path)

# TABLE 1: Experimental gait performance
# Values derived from previously reported experiment outputs.
performance = [
    {
        "terrain": "Flat",
        "gait": "Optimized Tripod",
        "cycles": 3,
        "forward_displacement_m": 0.26071,
        "lateral_displacement_m": -0.00761,
        "status": "Recorded locomotion"
    },
    {
        "terrain": "Flat",
        "gait": "Modified Wave",
        "cycles": 3,
        "forward_displacement_m": 0.01635,
        "lateral_displacement_m": 0.00060,
        "status": "Limited movement"
    },
    {
        "terrain": "Flat",
        "gait": "Modified Ripple",
        "cycles": 3,
        "forward_displacement_m": 0.01528,
        "lateral_displacement_m": 0.00055,
        "status": "Limited movement"
    },
    {
        "terrain": "Uneven",
        "gait": "Original Tripod",
        "cycles": 3,
        "forward_displacement_m": 0.27032,
        "lateral_displacement_m": -0.03212,
        "status": "Preliminary recording"
    },
    {
        "terrain": "Uneven",
        "gait": "Wave",
        "cycles": 3,
        "forward_displacement_m": 0.00013,
        "lateral_displacement_m": -0.00005,
        "status": "Negligible movement"
    },
    {
        "terrain": "Uneven",
        "gait": "Ripple",
        "cycles": 3,
        "forward_displacement_m": 0.00007,
        "lateral_displacement_m": -0.00009,
        "status": "Negligible movement"
    },
    {
        "terrain": "Uneven",
        "gait": "Crab Walk",
        "cycles": 3,
        "forward_displacement_m": 0.00009,
        "lateral_displacement_m": -0.00010,
        "status": "Lateral locomotion unsuccessful"
    }
]

save_table("table1_gait_performance.csv", performance)

# TABLE 2: Data quality
quality = [
    {"indicator": "Total CSV files", "value": 68},
    {"indicator": "Nonempty files", "value": 67},
    {"indicator": "Empty files", "value": 1},
    {"indicator": "Recordings <=180 seconds", "value": 51},
    {"indicator": "Recordings >180 seconds", "value": 16},
    {"indicator": "Files with nonfinite values", "value": 0},
    {"indicator": "Overlapping position-IMU candidates", "value": 7},
    {"indicator": "Furrowed Tripod synchronized pairs", "value": 0}
]

save_table("table2_data_quality.csv", quality)

# TABLE 3: Adaptive controller validation
adaptive = [
    {
        "test": "Synthetic stable state",
        "expected": "TRIPOD",
        "observed": "TRIPOD",
        "status": "PASS"
    },
    {
        "test": "Synthetic moderate tilt",
        "expected": "RIPPLE",
        "observed": "RIPPLE",
        "status": "PASS"
    },
    {
        "test": "Synthetic high tilt",
        "expected": "WAVE",
        "observed": "WAVE",
        "status": "PASS"
    },
    {
        "test": "Synthetic unsafe tilt",
        "expected": "HOLD",
        "observed": "HOLD",
        "status": "PASS"
    },
    {
        "test": "Synthetic high angular velocity",
        "expected": "HOLD",
        "observed": "HOLD",
        "status": "PASS"
    },
    {
        "test": "Live stable IMU evaluation",
        "expected": "TRIPOD",
        "observed": "TRIPOD",
        "status": "PASS"
    },
    {
        "test": "Offline Tripod IMU replay",
        "expected": "TRIPOD/RIPPLE",
        "observed": "TRIPOD/RIPPLE",
        "status": "PASS"
    }
]

save_table("table3_adaptive_validation.csv", adaptive)

print("\nALL THREE RESEARCH TABLES CREATED")
