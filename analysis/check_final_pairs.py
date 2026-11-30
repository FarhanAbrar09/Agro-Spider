import csv
from pathlib import Path

root = Path("experiments")

pairs = {
    "uneven_tripod": ("uneven_20261121_115118.csv", "imu_uneven_20261121_115119.csv"),
    "uneven_wave": ("uneven_20261121_123738.csv", "imu_uneven_20261121_123740.csv"),
    "uneven_ripple": ("uneven_20261121_124125.csv", "imu_uneven_20261121_124126.csv"),
    "uneven_crab": ("uneven_20261121_130515.csv", "imu_uneven_20261121_130516.csv"),
    "furrowed_tripod": ("furrowed_20261121_153806.csv", "imu_furrowed_20261121_153807.csv"),
    "furrowed_wave": ("furrowed_20261121_153846.csv", "imu_furrowed_20261121_153847.csv"),
    "furrowed_ripple": ("furrowed_20261121_154020.csv", "imu_furrowed_20261121_154021.csv"),
    "furrowed_crab": ("furrowed_20261121_154115.csv", "imu_furrowed_20261121_154115.csv"),
}

def window(path):
    with path.open(newline="") as f:
        rows = csv.DictReader(f)
        first = next(rows, None)
        last = first
        count = int(first is not None)
        for row in rows:
            last = row
            count += 1
    if not first:
        return None
    return float(first["sim_time"]), float(last["sim_time"]), count

results = []

for name, (pos_name, imu_name) in pairs.items():
    pos = root / pos_name
    imu = root / imu_name

    if not pos.exists() or not imu.exists():
        print(name, ": FILE MISSING")
        continue

    a = window(pos)
    b = window(imu)
    if a is None or b is None:
        print(name, ": EMPTY RECORDING")
        continue

    start = max(a[0], b[0])
    end = min(a[1], b[1])
    overlap = max(0, end - start)

    status = "OVERLAP_CANDIDATE" if overlap > 0 else "NO_OVERLAP"

    results.append({
        "experiment": name,
        "position_file": pos_name,
        "imu_file": imu_name,
        "overlap_start_s": round(start, 3),
        "overlap_end_s": round(end, 3),
        "overlap_duration_s": round(overlap, 3),
        "status": status
    })

    print(
        name,
        "| overlap:", round(overlap, 2), "seconds",
        "|", status
    )

output = Path("analysis/final_pair_check.csv")
with output.open("w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=results[0].keys())
    writer.writeheader()
    writer.writerows(results)

print("\nSaved:", output)
