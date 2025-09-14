from pynput import mouse
import rclpy
from rclpy.node import Node
from std_msgs.msg import Int32
import threading

class MouseClickPublisher(Node):
    def __init__(self):
        super().__init__('mouse_click_publisher')
        self.publisher_ = self.create_publisher(Int32, 'mouse_click_signal', 10)

        self.click_timer = None
        self.double_click_threshold = 0.8  # giây

        self.click_count = 0

        self.listener = mouse.Listener(on_click=self.on_click)
        self.listener.start()

    def on_click(self, x, y, button, pressed):
        if button == mouse.Button.left and pressed:
            self.click_count += 1

            # Reset timer cho xử lý số lượng click
            if self.click_timer is not None:
                self.click_timer.cancel()
            self.click_timer = threading.Timer(self.double_click_threshold, self.handle_clicks)
            self.click_timer.start()

    def handle_clicks(self):
        if self.click_count <= 2:
            self.publish_signal(0)
        elif self.click_count == 3:
            self.publish_signal(1)
        elif self.click_count == 4:
            self.publish_signal(2)
        elif self.click_count == 5:
            self.publish_signal(3)
        else:
            self.publish_signal(4)
        self.get_logger().info(f'Detected {self.click_count} click(s)')
        self.click_count = 0

    def publish_signal(self, value):
        msg = Int32()
        msg.data = value
        self.publisher_.publish(msg)
        self.get_logger().info(f'Published signal: {value}')


def main(args=None):
    rclpy.init(args=args)
    node = MouseClickPublisher()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    rclpy.shutdown()

