import csv
import math
from pathlib import Path

folder = Path("experiments")
output = Path("analysis/experiment_inventory.csv")

records = []

for path in sorted(folder.glob("*.csv")):
    with path.open(newline="") as f:
        reader = csv.DictReader(f)
        columns = reader.fieldnames or []

        count = 0
        first = None
        last = None
        invalid = 0

        for row in reader:
            count += 1

            if first is None:
                first = row
            last = row

            for value in row.values():
                try:
                    if value and not math.isfinite(float(value)):
                        invalid += 1
                except (ValueError, TypeError):
                    pass

    duration = ""
    dx = ""
    dy = ""
    dz = ""

    if first and last:
        try:
            duration = (
                float(last["sim_time"]) -
                float(first["sim_time"])
            )
        except (KeyError, ValueError):
            pass

        if all(k in columns for k in ("x", "y", "z")):
            try:
                dx = float(last["x"]) - float(first["x"])
                dy = float(last["y"]) - float(first["y"])
                dz = float(last["z"]) - float(first["z"])
            except (ValueError, TypeError):
                pass

    records.append({
        "filename": path.name,
        "samples": count,
        "duration_s": duration,
        "dx_m": dx,
        "dy_m": dy,
        "dz_m": dz,
        "nonfinite_values": invalid,
        "columns": "|".join(columns)
    })

with output.open("w", newline="") as f:
    writer = csv.DictWriter(
        f,
        fieldnames=records[0].keys()
        if records else ["filename"]
    )
    writer.writeheader()
    writer.writerows(records)

print("===== EXPERIMENT AUDIT =====")
print("Total CSV files:", len(records))
print("Empty files:", sum(r["samples"] == 0 for r in records))
print(
    "Files containing non-finite values:",
    sum(r["nonfinite_values"] > 0 for r in records)
)
print("Inventory saved:", output)

print("\n===== LATEST RECORDINGS =====")
for r in records[-12:]:
    print(
        r["filename"],
        "| samples:", r["samples"],
        "| duration:", r["duration_s"],
        "| dx:", r["dx_m"]
    )
