# SPDX-FileCopyrightText: 2026 KEISHI YONEZAWA
# SPDX-License-Identifier: BSD-3-Clause

from collections import deque

import rclpy
from rclpy.node import Node
from std_msgs.msg import Float64, Int32


class RevenueEstimator(Node):

    def __init__(self):
        super().__init__('revenue_estimator')

        self.declare_parameter('ecpm', 300.0)
        self.declare_parameter('ads_per_minute', 1.0)

        self.ecpm = self.get_parameter('ecpm').value
        self.ads_per_minute = self.get_parameter('ads_per_minute').value
        if self.ecpm < 0:
            self.get_logger().error(
                '広告単価が無効なため初期値300.0を使用します'
            )
            self.ecpm = 300.0

        if self.ads_per_minute < 0:
            self.get_logger().error(
                '広告頻度が無効なため初期値1.0を使用します'
            )
            self.ads_per_minute = 1.0
        self.get_logger().info(
            f'eCPM: {self.ecpm} 円, '
            f'広告頻度: {self.ads_per_minute} 回/分'
        )
        self.active_users = 0
        self.total_revenue = 0.0
        self.revenue_history = deque(maxlen=60)

        self.subscription = self.create_subscription(
            Int32,
            'active_users',
            self.listener_callback,
            10
        )

        self.publisher = self.create_publisher(
            Float64,
            'ad_revenue',
            10
        )
        self.forecast_publisher = self.create_publisher(
            Float64,
            'revenue_forecast',
            10
        )

        self.timer = self.create_timer(
            1.0,
            self.timer_callback
        )

    def listener_callback(self, msg):
        if msg.data < 0:
            self.get_logger().warn(
                f'無効な利用人数を受信しました: {msg.data}'
            )
            return

        self.active_users = msg.data
        self.get_logger().info(f'利用人数: {self.active_users}')

    def timer_callback(self):
        revenue = (
            self.active_users
            * (self.ads_per_minute / 60)
            * self.ecpm / 1000
        )

        self.total_revenue += revenue

        msg = Float64()
        msg.data = self.total_revenue
        self.publisher.publish(msg)
        self.revenue_history.append(revenue)

        average_revenue = (
            sum(self.revenue_history) / len(self.revenue_history)
        )

        forecast = average_revenue * 86400

        forecast_msg = Float64()
        forecast_msg.data = forecast
        self.forecast_publisher.publish(forecast_msg)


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
