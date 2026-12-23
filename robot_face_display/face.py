#!/usr/bin/python3
# SPDX-FileCopyrightText: 2026 Shuya Yata
# SPDX-License-Identifier: BSD-3-Clause

import rclpy
from rclpy.node import Node
from robot_face_display.face_art import make_face, COLORS, RESET

class Face(Node):
    def __init__(self):
        super().__init__("face")
        self.count = 0
        self.emotion = 'happy'
        self.create_timer(0.1, self.cb_timer)

    def cb_timer(self):
        self.count += 1
        eyes_closed = self.count % 25 < 2
        lines = make_face(self.emotion, eyes_closed=eyes_closed)
        text = '\033[2J\033[H'
        for line in lines:
            text += COLORS[self.emotion] + line + RESET + '\n'
        print(text, end='', flush=True)


def main():
    rclpy.init()
    node = Face()
    rclpy.spin(node)

