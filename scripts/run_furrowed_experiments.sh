#!/usr/bin/env bash
set -o pipefail

cd ~/agro_spider_ws
source /opt/ros/jazzy/setup.bash
source install/setup.bash

mkdir -p experiments/furrowed_runs

for item in \
  tripod:faster_fixed_uphill_3cycles.py \
  wave:wave_gait.py \
  ripple:ripple_gait.py \
  crab:crab_walk.py
do
  gait="${item%%:*}"
  script="${item#*:}"
  stamp=$(date +%Y%m%d_%H%M%S)

  echo "========== FURROWED: $gait =========="

  python3 -u scripts/uphill_logger.py \
    > "/tmp/furrow_${gait}_position.log" 2>&1 &
  POS=$!

  python3 -u scripts/imu_baseline_logger.py \
    > "/tmp/furrow_${gait}_imu.log" 2>&1 &
  IMU=$!

  sleep 3

  python3 -u "scripts/$script" \
    | tee "experiments/furrowed_runs/${gait}_${stamp}.log"
  STATUS=${PIPESTATUS[0]}

  kill -TERM "$POS" "$IMU" 2>/dev/null || true
  sleep 1
  kill -KILL "$POS" "$IMU" 2>/dev/null || true
  wait "$POS" "$IMU" 2>/dev/null || true

  if [ "$STATUS" -ne 0 ]; then
    echo "FAILED: $gait"
    exit "$STATUS"
  fi

  echo "FINISHED: $gait"
  sleep 3
done

echo "ALL FURROWED GAITS EXECUTED"
