#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from std_msgs.msg import Int32
from geometry_msgs.msg import Twist

class VoiceControlNode(Node):
    def __init__(self):
        super().__init__('voice_control_node')

        # Subscribe từ topic /voice (Int32)
        self.subscription = self.create_subscription(
            Int32,
            '/voice',
            self.command_callback,
            10
        )

        # Publisher để điều khiển robot
        self.cmd_vel_pub = self.create_publisher(Twist, '/cmd_vel', 10)

        # Khởi tạo trạng thái
        self.current_state = "STOP"
        self.normal_speed = 0.5
        self.turn_speed = 1.0

        # Timer chạy vòng lặp điều khiển
        self.timer = self.create_timer(0.1, self.control_loop)

        # Thông báo đã khởi động
        self.get_logger().info('🎙️ Voice Control Node started.')

    def command_callback(self, msg):
        command = msg.data
        self.get_logger().info(f'📥 Nhận lệnh giọng nói: {command}')
        
        if command == 0:
            self.set_state("STOP")
        elif command == 1:
            self.set_state("FORWARD")
        elif command == 2:
            self.set_state("LEFT")
        elif command == 3:
            self.set_state("RIGHT")
        elif command == 4:
            self.set_state("BACKWARD")
        else:
            self.get_logger().warn(f'⚠️ Lệnh không hợp lệ: {command}')
            self.set_state("STOP")

    def set_state(self, new_state):
        if new_state != self.current_state:
            self.current_state = new_state
            self.get_logger().info(f'🔁 Chuyển trạng thái: {self.current_state}')
            print(f'>> 📢 Trạng thái mới: {self.current_state}')  # In ra terminal

    def control_loop(self):
        twist = Twist()

        if self.current_state == "STOP":
            twist.linear.x = 0.0
            twist.angular.z = 0.0
        elif self.current_state == "FORWARD":
            twist.linear.x = self.normal_speed
            twist.angular.z = 0.0
        elif self.current_state == "BACKWARD":
            twist.linear.x = -self.normal_speed
            twist.angular.z = 0.0
        elif self.current_state == "LEFT":
            twist.linear.x = 0.0
            twist.angular.z = self.turn_speed
        elif self.current_state == "RIGHT":
            twist.linear.x = 0.0
            twist.angular.z = -self.turn_speed

        self.cmd_vel_pub.publish(twist)

def main(args=None):
    rclpy.init(args=args)
    node = VoiceControlNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
