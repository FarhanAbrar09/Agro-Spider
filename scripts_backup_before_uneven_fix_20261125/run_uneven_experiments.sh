#!/usr/bin/env bash
set -o pipefail

cd ~/agro_spider_ws
source /opt/ros/jazzy/setup.bash
source install/setup.bash

mkdir -p experiments
mkdir -p experiments/uneven_runs

declare -A GAITS=(
    [tripod]="faster_fixed_uphill_3cycles.py"
    [wave]="wave_gait.py"
    [ripple]="ripple_gait.py"
    [crab]="crab_walk.py"
)

for gait in tripod wave ripple crab; do
    echo "================================="
    echo "STARTING UNEVEN TERRAIN: $gait"
    echo "================================="

    timestamp=$(date +%Y%m%d_%H%M%S)

    python3 -u scripts/uphill_logger.py \
        > "/tmp/${gait}_position.log" 2>&1 &
    pos_pid=$!

    python3 -u scripts/imu_baseline_logger.py \
        > "/tmp/${gait}_imu.log" 2>&1 &
    imu_pid=$!

    sleep 3

    echo "Position logger PID: $pos_pid"
    echo "IMU logger PID: $imu_pid"

    python3 -u "scripts/${GAITS[$gait]}" \
        | tee "experiments/uneven_runs/${gait}_${timestamp}.log"
    gait_status=${PIPESTATUS[0]}

    kill -TERM "$pos_pid" "$imu_pid" 2>/dev/null || true
    sleep 2
    kill -KILL "$pos_pid" "$imu_pid" 2>/dev/null || true
    wait "$pos_pid" "$imu_pid" 2>/dev/null || true

    if [ "$gait_status" -ne 0 ]; then
        echo "ERROR: $gait failed. Stopping experiments."
        exit "$gait_status"
    fi

    echo "FINISHED: $gait"
    sleep 3
done

echo "================================="
echo "ALL UNEVEN TERRAIN GAITS EXECUTED"
echo "================================="
