#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import PointCloud2
from geometry_msgs.msg import TransformStamped
from tf2_ros.transform_broadcaster import TransformBroadcaster


class PointCloudFrameChange(Node):
    def __init__(self):
        super().__init__('point_cloud_frame_change')
        self.tf_broadcaster = TransformBroadcaster(self)
        self.new_point_cloud_frame_parameter = self.declare_parameter('new_point_cloud_frame', 'new_cloud_frame')
        self.point_cloud_sub = self.create_subscription(PointCloud2, 'point_cloud', self.point_cloud_callback, 10)
        self.point_cloud_pub = self.create_publisher(PointCloud2, 'point_cloud_frame_change', 10)

    def point_cloud_callback(self, msg: PointCloud2):
        self.get_logger().info('Receiving point cloud and casting', once=True)
        new_point_cloud_frame = self.get_parameter('new_point_cloud_frame').value
        assert isinstance(new_point_cloud_frame, str)
        msg.header.frame_id = new_point_cloud_frame
        self.point_cloud_pub.publish(msg)



if __name__ == '__main__':
    rclpy.init()
    node = PointCloudFrameChange()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()