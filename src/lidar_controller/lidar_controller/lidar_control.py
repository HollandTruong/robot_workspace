import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
import serial

class LidarController(Node):
    def __init__(self):
        super().__init__('lidar_controller')
        self.subscription = self.create_subscription(
            LaserScan,
            '/scan',
            self.listener_callback,
            10
        )
        self.ser = serial.Serial('/dev/ttyUSB0', 9600)
        self.threshold = 0.5  # mét

    def listener_callback(self, msg):
        # Góc quét:
        front = list(msg.ranges[0:10]) + list(msg.ranges[-10:])
        left = list(msg.ranges[80:100])
        right = list(msg.ranges[260:280])

        def valid_min(data):
            valid = [r for r in data if 0.05 < r < 5.0]
            return min(valid) if valid else 99.0

        front_min = valid_min(front)
        left_min = valid_min(left)
        right_min = valid_min(right)

        if front_min < self.threshold:
            if left_min > self.threshold:
                self.ser.write(b'L')  # Rẽ trái
                self.get_logger().info("Vật cản phía trước → Rẽ TRÁI")
            elif right_min > self.threshold:
                self.ser.write(b'R')  # Rẽ phải
                self.get_logger().info("Vật cản phía trước → Rẽ PHẢI")
            else:
                self.ser.write(b'S')  # Dừng
                self.get_logger().info("Tắc cả 3 hướng → DỪNG")
        else:
            self.ser.write(b'F')  # Tiếp tục đi thẳng
            self.get_logger().info("Đường trống → TIẾN")

def main(args=None):
    rclpy.init(args=args)
    node = LidarController()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()
