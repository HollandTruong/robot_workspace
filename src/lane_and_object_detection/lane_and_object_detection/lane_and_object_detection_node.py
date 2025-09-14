#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from ultralytics import YOLO
from ament_index_python.packages import get_package_share_directory
import cv2
import os
import numpy as np

class ObjectDetectionNode(Node):
    def __init__(self):
        super().__init__('object_detection_node')

        model_path = os.path.join(
            get_package_share_directory('object_detection'),
            'best.pt'
        )
        self.get_logger().info(f"🚀 Loading YOLOv8 model from: {model_path}")
        self.yolo_model = YOLO(model_path)

        self.subscriber = self.create_subscription(
            Image,
            '/camera/image_raw',
            self.image_callback,
            10
        )

        self.publisher = self.create_publisher(Image, 'object/image_raw', 10)

        self.class_names = list(self.yolo_model.names.values())
        self.get_logger().info("🚦 ObjectDetectionNode đã khởi động.")
        print("🧠 Process ID:", os.getpid())

        cv2.namedWindow("Object Detection", cv2.WINDOW_NORMAL)
        cv2.resizeWindow("Object Detection", 1280, 720)

    def image_msg_to_cv2(self, msg):
        if msg.encoding != 'bgr8':
            raise ValueError("Chỉ hỗ trợ encoding 'bgr8' khi không dùng cv_bridge.")
        img = np.frombuffer(msg.data, dtype=np.uint8).reshape((msg.height, msg.width, 3))
        return img

    def cv2_to_image_msg(self, cv_image):
        msg = Image()
        msg.height, msg.width = cv_image.shape[:2]
        msg.encoding = 'bgr8'
        msg.step = msg.width * 3
        msg.data = cv_image.tobytes()
        msg.header.stamp = self.get_clock().now().to_msg()
        return msg

    def image_callback(self, msg):
        self.get_logger().info("✅ Đã nhận được ảnh từ topic.")
        try:
            frame = self.image_msg_to_cv2(msg)
            visual = frame.copy()

            results = self.yolo_model.predict(
                frame,
                conf=0.4,
                show=False,
                verbose=False
            )

            for result in results:
                for box in result.boxes.cpu().numpy():
                    x1, y1, x2, y2 = box.xyxy[0].astype(int)
                    score = float(box.conf[0])
                    class_id = int(box.cls[0])
                    class_name = self.class_names[class_id]

                    color = (0, 255, 0)
                    cv2.rectangle(visual, (x1, y1), (x2, y2), color, 2)
                    cv2.putText(visual, f"{class_name} {score:.2f}", (x1, y1 - 10),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)

            result_msg = self.cv2_to_image_msg(visual)
            self.publisher.publish(result_msg)

            cv2.imshow("Object Detection", visual)
            cv2.waitKey(1)

        except Exception as e:
            self.get_logger().error(f"Lỗi xử lý ảnh: {e}")

def main(args=None):
    rclpy.init(args=args)
    node = ObjectDetectionNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()
        cv2.destroyAllWindows()

if __name__ == '__main__':
    main()
