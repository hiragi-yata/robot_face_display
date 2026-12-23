#!/usr/bin/python3
# SPDX-FileCopyrightText: 2026 Shuya Yata
# SPDX-License-Identifier: BSD-3-Clause

import rclpy
from rclpy.node import Node
from robot_face_display.face_art import make_face, COLORS, RESET
from std_msgs.msg import Float32, String

class Face(Node):
    def __init__(self):
        super().__init__("face")
        self.count = 0
        self.emotion = 'happy'
        self.battery = 100.0
        self.create_subscription(Float32, 'battery', self.cb_battery, 10)
        self.create_timer(0.1, self.cb_timer)
        self.pub = self.create_publisher(String, 'emotion', 10)
        self.last_emotion = ''

    def cb_timer(self):
        self.count += 1
        if self.battery < 20.0:
            self.emotion = 'sleepy'
        else:
            self.emotion = 'happy'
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


def main():
    rclpy.init()
    node = Face()
    rclpy.spin(node)

