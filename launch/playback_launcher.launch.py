from launch import LaunchDescription
from launch_ros.actions import Node()
from launch.actions import IncludeLaunchDescription, ExecuteProcess, DeclareLaunchArgument
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import PathJoinSubstitution, LaunchConfiguration, PythonExpression
from launch.conditions import IfCondition
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    DeclareLaunchArgument(
        'dataset_home',
        default_value='~/CNITECH_dataset',
        description='Path to the dataset home directory'
    )
    DeclareLaunchArgument(
        'sequence',
        default_value='seq02',
        description='Sequence to playback'
    )

    DeclareLaunchArgument(
        'rate',
        default_value='1.0',
        description='Rate to playback the bag file at'
    )

    data_set_path = LaunchConfiguration('dataset_home')
    sequence = LaunchConfiguration('sequence')

    bag_path_join = PathJoinSubstitution([data_set_path, sequence, 'bag' , sequence, '.bag'])

    tf_tree_and_frame_reconfiguration_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(PathJoinSubstitution([FindPackageShare('CNITECH_lidar_ros'),
         'launch', 'tree_frame_rename.launch.py']))
    )

    playback_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(PathJoinSubstitution([FindPackageShare('ros2bag'),
         'launch', 'playback.launch.py'])),
        launch_arguments={
            'bag_path': bag_path_join,
            'rate': LaunchConfiguration('rate')
        }.items()
    )

    return LaunchDescription([
        tf_tree_and_frame_reconfiguration_launch,
        playback_launch,
    ])
