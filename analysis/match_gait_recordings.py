import csv
import re
from datetime import datetime
from pathlib import Path

ROOT = Path("experiments")
OUTPUT = Path("analysis/gait_recording_matches.csv")

log_folders = {
    "uneven": ROOT / "uneven_runs",
    "furrowed": ROOT / "furrowed_runs",
}

def timestamp(name):
    m = re.search(r"(\d{8}_\d{6})", name)
    if not m:
        return None
    try:
        return datetime.strptime(m.group(1), "%Y%m%d_%H%M%S")
    except ValueError:
        return None

records = []

for terrain, folder in log_folders.items():
    logs = sorted(folder.glob("*.log"))

    position_files = sorted(ROOT.glob(f"{terrain}_*.csv"))
    imu_files = sorted(ROOT.glob(f"imu_{terrain}_*.csv"))

    for log in logs:
        log_time = timestamp(log.name)
        gait = log.name.split("_")[0]

        for kind, files in [
            ("position", position_files),
            ("imu", imu_files)
        ]:
            candidates = []

            for file in files:
                file_time = timestamp(file.name)

                if log_time and file_time:
                    difference = (
                        log_time - file_time
                    ).total_seconds()

                    # Logger should normally start before gait.
                    if 0 <= difference <= 120:
                        candidates.append((difference, file))

            candidates.sort(key=lambda x: x[0])

            if len(candidates) == 1:
                match = candidates[0][1].name
                status = "SINGLE_TIMESTAMP_CANDIDATE"
            elif len(candidates) > 1:
                match = candidates[0][1].name
                status = "AMBIGUOUS_MULTIPLE_CANDIDATES"
            else:
                match = ""
                status = "NO_MATCH"

            records.append({
                "terrain": terrain,
                "gait": gait,
                "log": log.name,
                "recording_type": kind,
                "matched_csv": match,
                "status": status
            })

with OUTPUT.open("w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=records[0].keys())
    writer.writeheader()
    writer.writerows(records)

print("===== GAIT RECORDING MATCHES =====")

for r in records:
    print(
        r["terrain"],
        r["gait"],
        r["recording_type"],
        "=>",
        r["matched_csv"] or "NOT FOUND",
        "|",
        r["status"]
    )

print("\nSaved:", OUTPUT)
