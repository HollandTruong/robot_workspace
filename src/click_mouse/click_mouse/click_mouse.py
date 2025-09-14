#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from std_msgs.msg import Int32
from geometry_msgs.msg import Twist

class MouseClickControlNode(Node):
    def __init__(self):
        super().__init__('mouse_click_control_node')

        self.subscription = self.create_subscription(
            Int32,
            '/mouse_click_signal',
            self.int_callback,
            10
        )

        self.cmd_vel_pub = self.create_publisher(Twist, '/cmd_vel', 10)

        self.current_state = "STOP"
        self.normal_speed = 3.0
        self.turn_speed = 1.5
        self.timer = self.create_timer(0.1, self.control_loop)

        self.get_logger().info('Mouse Click Control Node started.')

    def int_callback(self, msg):
        if msg.data == 0:
            self.set_state("STOP")
        elif msg.data == 1:
            self.set_state("MOVE_FORWARD")
        elif msg.data == 2:
            self.set_state("TURN_LEFT")
        elif msg.data == 3:
            self.set_state("TURN_RIGHT")
        elif msg.data == 4:
            self.set_state("MOVE_BACKWARD")
        else:
            self.get_logger().warn(f'Unknown command: {msg.data}')
            self.set_state("STOP")

    def set_state(self, new_state):
        if new_state != self.current_state:
            self.current_state = new_state
            print(f'>> {self.current_state}')  # Hiển thị trạng thái trên terminal

    def control_loop(self):
        twist = Twist()

        if self.current_state == "STOP":
            twist.linear.x = 0.0
            twist.angular.z = 0.0

        elif self.current_state == "MOVE_FORWARD":
            twist.linear.x = self.normal_speed
            twist.angular.z = 0.0

        elif self.current_state == "MOVE_BACKWARD":
            twist.linear.x = -self.normal_speed
            twist.angular.z = 0.0

        elif self.current_state == "TURN_LEFT":
            twist.linear.x = 0.0
            twist.angular.z = self.turn_speed

        elif self.current_state == "TURN_RIGHT":
            twist.linear.x = 0.0
            twist.angular.z = -self.turn_speed

        self.cmd_vel_pub.publish(twist)

def main(args=None):
    rclpy.init(args=args)
    node = MouseClickControlNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()