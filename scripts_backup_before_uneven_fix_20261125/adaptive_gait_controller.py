import argparse
import csv
import math
import subprocess
import time
from pathlib import Path

def select_gait(tilt, gyro):
    """Conservative experimental decision rules."""
    if tilt >= 12 or gyro >= 1.20:
        return "HOLD"
    if tilt >= 5 or gyro >= 0.55:
        return "WAVE"
    if tilt >= 2 or gyro >= 0.25:
        return "RIPPLE"
    return "TRIPOD"

def run_self_test():
    cases = [
        (0.5, 0.02, "TRIPOD"),
        (3.0, 0.10, "RIPPLE"),
        (7.0, 0.30, "WAVE"),
        (14.0, 0.20, "HOLD"),
        (0.5, 1.50, "HOLD"),
    ]
    for tilt, gyro, expected in cases:
        result = select_gait(tilt, gyro)
        print(
            f"tilt={tilt:.1f}, gyro={gyro:.2f}"
            f" -> {result} | "
            f"{'PASS' if result == expected else 'FAIL'}"
        )
        assert result == expected
    print("ALL DECISION RULE TESTS PASSED")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--execute-tripod", action="store_true")
    parser.add_argument("--seconds", type=float, default=5)
    args = parser.parse_args()

    if args.self_test:
        run_self_test()
        return

    import rclpy
    from rclpy.node import Node
    from rclpy.qos import qos_profile_sensor_data
    from sensor_msgs.msg import Imu

    class IMUMonitor(Node):
        def __init__(self):
            super().__init__("agro_adaptive_gait_controller")
            self.samples = []
            self.last_received = None
            self.subscription = self.create_subscription(
                Imu,
                "/agro_spider/imu",
                self.callback,
                qos_profile_sensor_data
            )

        def callback(self, msg):
            q = msg.orientation
            norm = math.sqrt(
                q.w*q.w + q.x*q.x +
                q.y*q.y + q.z*q.z
            )
            if norm < 1e-8:
                return

            w, x, y, z = (
                q.w/norm, q.x/norm,
                q.y/norm, q.z/norm
            )

            roll = math.degrees(math.atan2(
                2*(w*x + y*z),
                1 - 2*(x*x + y*y)
            ))

            pitch = math.degrees(math.asin(
                max(-1.0, min(1.0, 2*(w*y-z*x)))
            ))

            a = msg.angular_velocity
            gyro = math.sqrt(
                a.x*a.x + a.y*a.y + a.z*a.z
            )

            if all(map(math.isfinite, (roll, pitch, gyro))):
                self.samples.append((roll, pitch, gyro))
                self.last_received = time.monotonic()

    rclpy.init()
    node = IMUMonitor()

    try:
        print("Collecting live IMU data...", flush=True)
        finish = time.monotonic() + args.seconds

        while time.monotonic() < finish:
            rclpy.spin_once(node, timeout_sec=0.1)

        if not node.samples:
            print("RESULT: HOLD - no IMU measurements")
            return

        # Maximum observed absolute orientation and angular motion
        tilt = max(
            max(abs(roll), abs(pitch))
            for roll, pitch, _ in node.samples
        )
        gyro = max(v[2] for v in node.samples)

        stale = (
            node.last_received is None or
            time.monotonic() - node.last_received > 1.0
        )

        gait = "HOLD" if stale else select_gait(tilt, gyro)

        print("\n===== ADAPTIVE GAIT DECISION =====")
        print("IMU samples:", len(node.samples))
        print("Maximum tilt:", round(tilt, 3), "deg")
        print("Maximum gyro:", round(gyro, 4), "rad/s")
        print("Selected gait:", gait)
        print("IMU stale:", stale)

        output = Path("analysis/adaptive/decisions.csv")
        output.parent.mkdir(parents=True, exist_ok=True)

        newfile = not output.exists()
        with output.open("a", newline="") as f:
            writer = csv.writer(f)
            if newfile:
                writer.writerow([
                    "timestamp", "samples", "max_tilt_deg",
                    "max_gyro_rad_s", "selected_gait",
                    "executed", "exit_code"
                ])

            executed = False
            exit_code = ""

            # Only Tripod is permitted in automatic execution mode.
            if args.execute_tripod and gait == "TRIPOD":
                print("\nExecuting validated Tripod candidate...")
                executed = True
                result = subprocess.run(
                    ["python3", "-u",
                     "scripts/tripod_optimized.py"],
                    check=False
                )
                exit_code = result.returncode
                print("Gait exit code:", exit_code)

            elif args.execute_tripod:
                print(
                    "Execution blocked: selected gait "
                    "has not been approved for automatic motion."
                )

            else:
                print("Decision-only test; no gait executed.")

            writer.writerow([
                time.strftime("%Y-%m-%d %H:%M:%S"),
                len(node.samples),
                round(tilt, 4),
                round(gyro, 5),
                gait,
                executed,
                exit_code
            ])

        print("Decision recorded:", output)

    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == "__main__":
    main()
