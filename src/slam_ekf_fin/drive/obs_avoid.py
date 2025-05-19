#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from sensor_msgs.msg import LaserScan

class ObstacleAvoider(Node):
    def __init__(self):
        super().__init__('obstacle_avoider')
        self.cmd_pub = self.create_publisher(Twist, '/cmd_vel', 10)
        self.scan_sub = self.create_subscription(LaserScan, '/scan', self.scan_callback, 10)
        self.timer = self.create_timer(0.1, self.stop_if_no_scan)
        self.obstacle_detected = False

    def scan_callback(self, msg: LaserScan):
        ranges = list(msg.ranges)
        angle_min = msg.angle_min
        angle_max = msg.angle_max
        angle_inc = msg.angle_increment
        n = len(ranges)
        front_angles = []
        front_ranges = []
        front_sector = 20 * 3.14 / 180  # 20 градусов в радианах
        for i in range(n):
            angle = angle_min + i * angle_inc
            if -front_sector < angle < front_sector:
                front_angles.append(angle)
                if msg.range_min < ranges[i] < msg.range_max:
                    front_ranges.append(ranges[i])
        min_front = min(front_ranges) if front_ranges else msg.range_max
        safe_distance = 0.5 
        twist = Twist()
        if min_front < safe_distance:
            self.get_logger().info("ПРепятствие!")
            twist.linear.x = 0.0
            twist.angular.z = 0.7  # быстрый поворот влево
            self.obstacle_detected = True
        else:
            twist.linear.x = 0.2
            twist.angular.z = 0.0
            self.obstacle_detected = False

        self.cmd_pub.publish(twist)

    def stop_if_no_scan(self):
        # Останавливаемся, если давно не было обновления лидара
        pass

def main(args=None):
    rclpy.init(args=args)
    node = ObstacleAvoider()
    node.get_logger().info("Старт скрипта")
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    rclpy.shutdown()

if __name__ == "__main__":
    main()
