import csv
import math
from pathlib import Path

source = Path("analysis/experiment_inventory.csv")
output = Path("analysis/experiment_summary.csv")

with source.open(newline="") as f:
    records = list(csv.DictReader(f))

def identify_terrain(name):
    name = name.lower()

    if "slope" in name or "uphill" in name:
        return "Slope"
    if "uneven" in name:
        return "Uneven"
    if "furrowed" in name:
        return "Furrowed"
    if "flat" in name:
        return "Flat"
    return "Unknown"

def identify_gait(name):
    name = name.lower()

    if "tripod" in name:
        return "Tripod"
    if "wave" in name:
        return "Wave"
    if "ripple" in name:
        return "Ripple"
    if "crab" in name:
        return "Crab"
    return "Unidentified"

summary = []

for r in records:
    name = r["filename"]
    samples = int(r["samples"])

    duration = (
        float(r["duration_s"])
        if r["duration_s"] else None
    )

    if samples == 0:
        status = "EMPTY"
    elif duration is None or duration <= 0:
        status = "CHECK_TIMESTAMPS"
    elif duration > 180:
        status = "LONG_RECORDING"
    else:
        status = "CANDIDATE"

    summary.append({
        "filename": name,
        "terrain": identify_terrain(name),
        "gait": identify_gait(name),
        "samples": samples,
        "duration_s": round(duration, 3)
            if duration is not None else "",
        "dx_m": r["dx_m"],
        "dy_m": r["dy_m"],
        "dz_m": r["dz_m"],
        "status": status
    })

with output.open("w", newline="") as f:
    writer = csv.DictWriter(
        f,
        fieldnames=summary[0].keys()
    )
    writer.writeheader()
    writer.writerows(summary)

print("===== EXPERIMENT SUMMARY =====")
print("Total files:", len(summary))

for terrain in ("Flat", "Slope", "Uneven", "Furrowed", "Unknown"):
    selected = [r for r in summary if r["terrain"] == terrain]

    print(
        terrain,
        "| Files:", len(selected),
        "| Candidates:", sum(
            r["status"] == "CANDIDATE"
            for r in selected
        )
    )

print("\n===== GAIT IDENTIFICATION =====")

for gait in ("Tripod", "Wave", "Ripple", "Crab", "Unidentified"):
    print(
        gait,
        sum(r["gait"] == gait for r in summary)
    )

print("\nSaved:", output)
