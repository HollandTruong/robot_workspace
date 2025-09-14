import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
import serial

class CmdVelToSerial(Node):
    def __init__(self):
        super().__init__('cmdvel_to_serial')
        self.subscription = self.create_subscription(
            Twist,
            '/cmd_vel',
            self.listener_callback,
            10
        )
        self.ser = serial.Serial('/dev/ttyUSB0', 9600)

    def listener_callback(self, msg):
        linear = msg.linear.x
        angular = msg.angular.z
        cmd = 'S'
        if linear > 0.1:
            cmd = 'F'
        elif linear < -0.1:
            cmd = 'B'
        elif angular > 0.2:
            cmd = 'L'
        elif angular < -0.2:
            cmd = 'R'
        else:
            cmd = 'S'

        self.ser.write(cmd.encode())
        self.get_logger().info(f"Gửi lệnh: {cmd}")

def main(args=None):
    rclpy.init(args=args)
    node = CmdVelToSerial()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()
