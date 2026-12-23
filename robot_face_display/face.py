#!/usr/bin/python3
# SPDX-FileCopyrightText: 2026 Shuya Yata
# SPDX-License-Identifier: BSD-3-Clause

import rclpy
import time
from rclpy.node import Node
from robot_face_display.face_art import make_face, COLORS, RESET
from std_msgs.msg import Float32, String
from geometry_msgs.msg import Twist

class Face(Node):
    def __init__(self):
        super().__init__("face")
        self.count = 0
        self.emotion = 'happy'
        self.battery = 100.0
        self.create_subscription(Float32, 'battery', self.cb_battery, 10)
        self.pub = self.create_publisher(String, 'emotion', 10)
        self.last_emotion = ''
        self.distance = 100.0
        self.speed = 0.0
        self.turn = 0.0
        self.surprise_time = 0.0
        self.last_cmd_time = time.time()
        self.create_subscription(Twist, 'cmd_vel', self.cb_cmd_vel, 10)
        self.create_subscription(Float32, 'obstacle_distance', self.cb_obstacle, 10)
        self.create_timer(0.1, self.cb_timer)

    def cb_timer(self):
        self.count += 1
        self.emotion = self.decide_emotion()
        if self.emotion != self.last_emotion:
            msg = String()
            msg.data = self.emotion
            self.pub.publish(msg)
            self.last_emotion = self.emotion
        eyes_closed = self.count % 25 < 2
        lines = make_face(self.emotion, eyes_closed=eyes_closed)
        text = '\033[2J\033[H'
        for line in lines:
            text += COLORS[self.emotion] + line + RESET + '\n'
        print(text, end='', flush=True)

    def cb_battery(self, msg):
        self.battery = msg.data

    def cb_obstacle(self, msg):
        self.distance = msg.data

    def cb_cmd_vel(self, msg):
        if abs(msg.linear.x - self.speed) >= 0.3:
            self.surprise_time = time.time()
        self.speed = msg.linear.x
        self.turn = msg.angular.z
        self.last_cmd_time = time.time()

    def decide_emotion(self):
        now = time.time()
        if self.distance < 0.3:
            return 'scared'
        if now - self.surprise_time < 2.0:
            return 'surprised'
        if self.battery < 20.0:
            return 'sleepy'
        if self.speed != 0.0 or self.turn != 0.0:
            return 'excited'
        if now - self.last_cmd_time > 10.0:
            return 'bored'
        return 'happy'


def main():
    rclpy.init()
    node = Face()
    rclpy.spin(node)

