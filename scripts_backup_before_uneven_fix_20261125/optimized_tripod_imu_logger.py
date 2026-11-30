import rclpy
import csv
import math
from pathlib import Path
from datetime import datetime
from sensor_msgs.msg import Imu

rclpy.init()

node = rclpy.create_node('agro_spider_imu_logger')

folder = Path.home() / 'agro_spider_ws' / 'experiments'
folder.mkdir(exist_ok=True)

filename = folder / (
    'imu_flat_tripod_optimized_' +
    datetime.now().strftime('%Y%m%d_%H%M%S') + '.csv'
)

file = open(filename, 'w', newline='')
writer = csv.writer(file)

writer.writerow([
    'sim_time',
    'roll_deg',
    'pitch_deg',
    'yaw_deg',
    'gyro_x',
    'gyro_y',
    'gyro_z',
    'accel_x',
    'accel_y',
    'accel_z'
])

samples = 0

def callback(msg):
    global samples

    q = msg.orientation

    sinr = 2 * (q.w*q.x + q.y*q.z)
    cosr = 1 - 2 * (q.x*q.x + q.y*q.y)
    roll = math.atan2(sinr, cosr)

    sinp = 2 * (q.w*q.y - q.z*q.x)
    pitch = math.asin(max(-1, min(1, sinp)))

    siny = 2 * (q.w*q.z + q.x*q.y)
    cosy = 1 - 2 * (q.y*q.y + q.z*q.z)
    yaw = math.atan2(siny, cosy)

    t = msg.header.stamp.sec + msg.header.stamp.nanosec * 1e-9

    writer.writerow([
        t,
        math.degrees(roll),
        math.degrees(pitch),
        math.degrees(yaw),
        msg.angular_velocity.x,
        msg.angular_velocity.y,
        msg.angular_velocity.z,
        msg.linear_acceleration.x,
        msg.linear_acceleration.y,
        msg.linear_acceleration.z
    ])

    samples += 1

    if samples % 100 == 0:
        file.flush()
        print('IMU samples:', samples)

node.create_subscription(
    Imu,
    '/agro_spider/imu',
    callback,
    100
)

print('Recording fixed-gait IMU baseline.')
print('CSV:', filename)
print('Press Ctrl+C to stop.')

try:
    rclpy.spin(node)
except KeyboardInterrupt:
    pass
finally:
    file.flush()
    file.close()
    node.destroy_node()
    rclpy.shutdown()
    print('Samples recorded:', samples)
    print('Saved:', filename)
