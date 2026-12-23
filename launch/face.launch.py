# SPDX-FileCopyrightText: 2026 Shuya Yata
# SPDX-License-Identifier: BSD-3-Clause

import launch
import launch_ros.actions


def generate_launch_description():
    face = launch_ros.actions.Node(
        package='robot_face_display',
        executable='face',
        output='screen',
        parameters=[{
            'obstacle_threshold': 0.3,
            'low_battery_threshold': 20.0,
            'surprise_threshold': 0.3,
            'bored_timeout': 10.0,
        }],
    )
    return launch.LaunchDescription([face])
