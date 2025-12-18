from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        Node(
            package='CNITECH_lidar_ros',
            executable='static_transform_tree',
            name='static_transform_tree',
            output='screen',
        ),
        Node(
            package='CNITECH_lidar_ros',
            executable='point_cloud_frame_change',
            name='point_cloud_frame_change_vertical_lidar',
            output='screen',
            parameters=[
                {'new_point_cloud_frame': 'vertical_PandarXT32'}
            ],
            remappings=[
                ('point_cloud', '/vert/hesai/pandar'),
                ('point_cloud_frame_change', '/vertical/points')
            ]
        ),
        Node(
            package='CNITECH_lidar_ros',
            executable='point_cloud_frame_change',
            name='point_cloud_frame_change_horizontal_lidar',
            output='screen',
            parameters=[
                {'new_point_cloud_frame': 'horizontal_PandarXT32'}
            ],
            remappings=[
                ('point_cloud', '/hori/hesai/pandar'),
                ('point_cloud_frame_change', '/horizontal/points')
            ]
        )
    ])