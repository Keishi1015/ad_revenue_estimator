# SPDX-FileCopyrightText: 2026 KEISHI YONEZAWA
# SPDX-License-Identifier: BSD-3-Clause

import rclpy
from rclpy.node import Node
from std_msgs.msg import Int32


class RevenueEstimator(Node):

    def __init__(self):
        super().__init__('revenue_estimator')

        self.subscription = self.create_subscription(
            Int32,
            'active_users',
            self.listener_callback,
            10
        )

    def listener_callback(self, msg):
        self.get_logger().info(f'現在の利用人数: {msg.data}')


def main(args=None):
    rclpy.init(args=args)
    node = RevenueEstimator()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
