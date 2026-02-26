from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import IncludeLaunchDescription, ExecuteProcess, DeclareLaunchArgument
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import PathJoinSubstitution, LaunchConfiguration, PythonExpression
from launch.conditions import IfCondition, UnlessCondition
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    dataset_home_arg = DeclareLaunchArgument(
        'dataset_home',
        default_value='/home/nathan/CNITECH_dataset',
        description='Path to the dataset home directory'
    )
    sequence_arg = DeclareLaunchArgument(
        'sequence',
        default_value='seq02',
        description='Sequence to playback'
    )
    rate_arg = DeclareLaunchArgument(
        'rate',
        default_value='1.0',
        description='Rate to playback the bag file at'
    )
    viz_arg = DeclareLaunchArgument(
        'viz',
        default_value="true",
        choices=["true", "false"],
        description="true means point cloud dataset visualizer shows if not 'false' defaults to true"
    )

    repeat_arg = DeclareLaunchArgument(
        'repeat',
        default_value="false",
        choices=["true", "false"],
        description="set to true to get continuous bag playback if not 'false' defaults to true")

    data_set_path = LaunchConfiguration('dataset_home')
    sequence = LaunchConfiguration('sequence')
    bag_repeat = LaunchConfiguration('repeat')
    viz = LaunchConfiguration('viz')


    viz_expression = PythonExpression(["'true' if '", viz, "' != 'false' else 'false'"])
    repeat_expression = PythonExpression(["'true' if '", viz, "' != 'false' else 'false'"])

    bag_path_join = PathJoinSubstitution([data_set_path, sequence, 'bag' , sequence])

    rviz_config_path = PathJoinSubstitution([FindPackageShare('CNITECH_lidar_ros'),
     'config', 'viewer.rviz'])

    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        arguments=['-d', rviz_config_path],
        condition=IfCondition(viz_expression),
        output='screen'
    )

    tf_tree_and_frame_reconfiguration_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(PathJoinSubstitution([FindPackageShare('CNITECH_lidar_ros'),
         'launch', 'tree_frame_rename.launch.py']))
    )

    play_back_process_no_loop = ExecuteProcess(
        cmd=[
            'ros2', 'bag', 'play', bag_path_join,
            '--rate', LaunchConfiguration('rate') 
        ],
        output='log',
        condition=UnlessCondition(bag_repeat)
    )

    play_back_process_loop = ExecuteProcess(
        cmd=[
            'ros2', 'bag', 'play', bag_path_join,
            '--rate', LaunchConfiguration('rate'), "--loop"
        ],
        output='log',
        condition=IfCondition(bag_repeat)
    )

    return LaunchDescription([
        dataset_home_arg,
        sequence_arg,
        rate_arg,
        repeat_arg,
        rviz_node,
        tf_tree_and_frame_reconfiguration_launch,
        play_back_process_no_loop,
        play_back_process_loop
    ])
