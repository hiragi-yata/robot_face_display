#!/usr/bin/python3
# SPDX-FileCopyrightText: 2026 Shuya Yata
# SPDX-License-Identifier: BSD-3-Clause

import rclpy
import time
import sys
import random
import math
from rclpy.node import Node
from robot_face_display.face_art import make_face, COLORS, RESET
from std_msgs.msg import Float32, String
from geometry_msgs.msg import Twist
from std_srvs.srv import Trigger


class Face(Node):
    def __init__(self):
        super().__init__("face")
        self.declare_parameter('obstacle_threshold', 0.3)
        self.declare_parameter('low_battery_threshold', 20.0)
        self.declare_parameter('surprise_threshold', 0.3)
        self.declare_parameter('bored_timeout', 10.0)
        self.declare_parameter('phrases', ['こんにちは！', 'よろしくね！', '今日もがんばろう！'])
        self.obstacle_threshold = self.get_parameter('obstacle_threshold').value
        self.low_battery_threshold = self.get_parameter('low_battery_threshold').value
        self.surprise_threshold = self.get_parameter('surprise_threshold').value
        self.bored_timeout = self.get_parameter('bored_timeout').value
        self.phrases = self.get_parameter('phrases').value
        if self.obstacle_threshold <= 0.0:
            self.get_logger().error('obstacle_threshold must be greater than 0')
            raise ValueError('invalid parameter')
        if self.low_battery_threshold < 0.0 or self.low_battery_threshold > 100.0:
            self.get_logger().error('low_battery_threshold must be between 0 and 100')
            raise ValueError('invalid parameter')
        if self.surprise_threshold <= 0.0:
            self.get_logger().error('surprise_threshold must be greater than 0')
            raise ValueError('invalid parameter')
        if self.bored_timeout <= 0.0:
            self.get_logger().error('bored_timeout must be greater than 0')
            raise ValueError('invalid parameter')
        if len(self.phrases) == 0:
            self.get_logger().error('phrases must not be empty')
            raise ValueError('invalid parameter')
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
        self.speech = ''
        self.shown = 0
        self.speech_done_time = 0.0
        self.create_service(Trigger, 'talk', self.cb_talk)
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
        if self.speech != '':
            if self.shown < len(self.speech):
                self.shown += 1
            elif self.speech_done_time == 0.0:
                self.speech_done_time = time.time()
            elif time.time() - self.speech_done_time > 3.0:
                self.speech = ''
        talking = self.speech != '' and self.shown < len(self.speech)
        mouth_open = talking and self.count % 4 < 2
        lines = make_face(self.emotion, eyes_closed=eyes_closed,
                          mouth_open=mouth_open, speech=self.speech[:self.shown])
        text = '\033[2J\033[H'
        for line in lines:
            text += COLORS[self.emotion] + line + RESET + '\n'
        print(text, end='', flush=True)

    def cb_talk(self, request, response):
        self.speech = random.choice(self.phrases)
        self.shown = 0
        self.speech_done_time = 0.0
        response.success = True
        response.message = self.speech
        return response

    def cb_battery(self, msg):
        if math.isnan(msg.data) or msg.data < 0.0 or msg.data > 100.0:
            self.get_logger().warn('invalid battery value')
            return
        self.battery = msg.data

    def cb_obstacle(self, msg):
        if math.isnan(msg.data) or msg.data < 0.0:
            self.get_logger().warn('invalid obstacle distance')
            return
        self.distance = msg.data

    def cb_cmd_vel(self, msg):
        if math.isnan(msg.linear.x) or math.isnan(msg.angular.z):
            self.get_logger().warn('invalid cmd_vel')
            return
        if abs(msg.linear.x - self.speed) >= self.surprise_threshold:
            self.surprise_time = time.time()
        self.speed = msg.linear.x
        self.turn = msg.angular.z
        self.last_cmd_time = time.time()

    def decide_emotion(self):
        now = time.time()
        if self.distance < self.obstacle_threshold:
            return 'scared'
        if now - self.surprise_time < 2.0:
            return 'surprised'
        if self.battery < self.low_battery_threshold:
            return 'sleepy'
        if self.speed != 0.0 or self.turn != 0.0:
            return 'excited'
        if self.speech != '':
            return 'happy'
        if now - self.last_cmd_time > self.bored_timeout:
            return 'bored'
        return 'happy'

def main():
    rclpy.init()
    try:
        node = Face()
    except ValueError:
        rclpy.shutdown()
        sys.exit(1)
    rclpy.spin(node)
