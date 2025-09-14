#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from std_msgs.msg import Int32
import speech_recognition as sr
import time

class VoicePublisher(Node):
    def __init__(self):
        super().__init__('voice_publisher')
        self.publisher_ = self.create_publisher(Int32, 'voice', 10)

        self.recognizer = sr.Recognizer()
        self.mic = sr.Microphone()

        self.get_logger().info("🎤 Voice node started. Đang lắng nghe...")

        self.listen_loop()

    def listen_loop(self):
        with self.mic as source:
            self.recognizer.adjust_for_ambient_noise(source)
            while rclpy.ok():
                try:
                    self.get_logger().info("🟡 Đang lắng nghe...")
                    audio = self.recognizer.listen(source, timeout=5)

                    self.get_logger().info("🧠 Đang nhận dạng...")
                    text = self.recognizer.recognize_google(audio, language='vi-VN')
                    text = text.lower()
                    self.get_logger().info(f"✅ Bạn nói: {text}")

                    command_code = self.interpret_command(text)
                    if command_code is not None:
                        msg = Int32()
                        msg.data = command_code
                        self.publisher_.publish(msg)
                        self.get_logger().info(f"📤 Gửi lệnh: {command_code}")
                    else:
                        self.get_logger().warn("⚠️ Không khớp với lệnh nào.")

                except sr.WaitTimeoutError:
                    self.get_logger().warn("⏳ Không phát hiện âm thanh...")
                except sr.UnknownValueError:
                    self.get_logger().warn("❌ Không hiểu được giọng nói.")
                except KeyboardInterrupt:
                    self.get_logger().info("⛔ Kết thúc node.")
                    break

                time.sleep(1)

    def interpret_command(self, text):
        # Dừng lại
        if any(word in text for word in ['dừng', 'stop', 'dừng lại', 'ngưng']):
            return 0
        # Đi thẳng
        elif any(word in text for word in ['đi thẳng', 'tiến', 'go straight', 'tiến lên']):
            return 1
        # Quẹo trái
        elif any(word in text for word in ['quẹo trái', 'rẽ trái', 'trái', 'sang trái', 'quay trái', 'turn left']):
            return 2
        # Quẹo phải
        elif any(word in text for word in ['quẹo phải', 'rẽ phải', 'phải', 'sang phải', 'quay phải', 'turn right']):
            return 3
        # Đi lùi
        elif any(word in text for word in ['lùi', 'đi lùi', 'back', 'backward', 'lui', 'lùi lại']):
            return 4
        else:
            return None

def main(args=None):
    rclpy.init(args=args)
    node = VoicePublisher()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()

