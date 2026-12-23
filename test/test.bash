#!/bin/bash
# SPDX-FileCopyrightText: 2026 Shuya Yata
# SPDX-License-Identifier: BSD-3-Clause

ng () {
    echo "${1}行目のテスト失敗"
    res=1
}

res=0

dir=~
[ "$1" != "" ] && dir="$1"

cd $dir/ros2_ws
source /opt/ros/jazzy/setup.bash
colcon build
source install/setup.bash

### 正常な入力のテスト ###
timeout 20 ros2 launch robot_face_display face.launch.py > /tmp/robot_face.log 2>&1 &
timeout 18 ros2 topic echo /emotion std_msgs/msg/String > /tmp/emotion.log &
sleep 5
ros2 topic pub --once /battery std_msgs/msg/Float32 "data: 10.0"
sleep 2
ros2 topic pub --once /obstacle_distance std_msgs/msg/Float32 "data: 0.1"
sleep 2
out=$(ros2 service call /talk std_srvs/srv/Trigger)
wait

cat /tmp/emotion.log
echo "${out}"

grep -q 'sleepy' /tmp/emotion.log || ng "$LINENO"
grep -q 'scared' /tmp/emotion.log || ng "$LINENO"
echo "${out}" | grep -q 'success=True' || ng "$LINENO"

### 変な入力のテスト ###
timeout 10 ros2 run robot_face_display face --ros-args -p low_battery_threshold:=-5.0 > /tmp/bad.log 2>&1
[ "$?" = 1 ] || ng "$LINENO"
grep -q 'low_battery_threshold must be between 0 and 100' /tmp/bad.log || ng "$LINENO"

[ "${res}" = 0 ] && echo OK
exit $res
