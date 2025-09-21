# Copyright 2025
# SPDX-License-Identifier: Apache-2.0

import os
from ament_index_python import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration


def generate_launch_description():
    pkg_share = get_package_share_directory('canopen_bringup')

    bus_config = os.path.join(pkg_share, 'config', 'bus.yml')
    master_config = os.path.join(pkg_share, 'config', 'master.dcf')
    # EDS 会通过 bus.yml 中的 defaults.dcf 相对路径解析

    can_if_arg = DeclareLaunchArgument(
        'can_interface_name', default_value='can0',
        description='物理 CAN 接口名，默认为 can0')

    # canopen_core 的通用启动文件
    device_container = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            os.path.join(get_package_share_directory('canopen_core'), 'launch', 'canopen.launch.py')
        ]),
        launch_arguments={
            # 传入最小 master 配置，满足当前 ros2_canopen 版本对参数的要求
            'master_config': master_config,
            'master_bin': '',
            'bus_config': bus_config,
            'can_interface_name': LaunchConfiguration('can_interface_name'),
        }.items()
    )

    return LaunchDescription([
        can_if_arg,
        device_container
    ])
