#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import TransformStamped
from tf2_ros import StaticTransformBroadcaster
import numpy as np
from scipy.spatial.transform import Rotation as R



class StaticTransformTree(Node):
    def __init__(self):
        super().__init__('static_transform_tree')
        self.horizontal_lidar_transform = StaticTransformBroadcaster(self)
        self.vertical_lidar_transform = StaticTransformBroadcaster(self)
        self.imu_transform = StaticTransformBroadcaster(self)

        self.horizontal_lidar_transform_msg = TransformStamped()
        self.vertical_lidar_transform_msg = TransformStamped()
        self.imu_transform_msg = TransformStamped()

        gps_imu_lever_arm = np.array([0.008887, 0.17894, 0.1415182], dtype=np.float32)
        gps_imu_lever_arm_tf = np.identity(4, dtype=np.float32)
        gps_imu_lever_arm_tf[0:3,3] = gps_imu_lever_arm

        vertical_lidar_to_horizontal_lidar = np.array(
            [-0.999426, -0.0196766,-0.0230227,-0.0246805,
            0.028974, -0.0694286,  -0.997288, -0.357088,
            0.0176259,  -0.997392,  0.0698698 ,-0.721804,
            0,0,0,1], dtype=np.float32).reshape(4,4)

        imu_to_lidar = np.identity(4, dtype=np.float32)        

        imu_to_lidar[0:3,0:3] = np.array([ 0.999999  ,0.001362  ,0.000843, 
                  -0.001354  ,0.999954,-0.009463,
                  -0.000855  ,0.009462  ,0.999955], dtype=np.float32).reshape(3,3)

        imu_to_lidar[0:3,3] = np.array([-0.050637, 0.033727, 0.094917], dtype=np.float32)

        imu_to_vertical_lidar = gps_imu_lever_arm_tf @ imu_to_lidar
        imu_to_horizontal_lidar = vertical_lidar_to_horizontal_lidar @ imu_to_vertical_lidar

        self.imu_transform_msg = self.create_transform_msg(imu_to_lidar, 'gps', 'imu_link')
        self.vertical_lidar_transform_msg = self.create_transform_msg(imu_to_vertical_lidar, 'imu_link', 'horizontal_PandarXT32')
        self.horizontal_lidar_transform_msg = self.create_transform_msg(imu_to_horizontal_lidar, 'horizontal_PandarXT32', 'vertical_PandarXT32')

        self.imu_transform.sendTransform(self.imu_transform_msg)
        self.vertical_lidar_transform.sendTransform(self.vertical_lidar_transform_msg)
        self.horizontal_lidar_transform.sendTransform(self.horizontal_lidar_transform_msg)

    def create_transform_msg(self, transform_matrix: np.ndarray, parent_frame: str, child_frame: str)->TransformStamped:
        rotation_R = R.from_matrix(transform_matrix[0:3,0:3])
        rotation_quaternion = rotation_R.as_quat()
        translation = transform_matrix[0:3,3]
        tf_msg = TransformStamped()
        tf_msg.header.stamp = self.get_clock().now().to_msg()
        tf_msg.header.frame_id = parent_frame
        tf_msg.child_frame_id = child_frame
        tf_msg.transform.translation.x = float(translation[0])
        tf_msg.transform.translation.y = float(translation[1])
        tf_msg.transform.translation.z = float(translation[2])
        tf_msg.transform.rotation.x = float(rotation_quaternion[0])
        tf_msg.transform.rotation.y = float(rotation_quaternion[1])
        tf_msg.transform.rotation.z = float(rotation_quaternion[2])
        tf_msg.transform.rotation.w = float(rotation_quaternion[3])
        return tf_msg

if __name__ == '__main__':
    rclpy.init()
    node = StaticTransformTree()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()