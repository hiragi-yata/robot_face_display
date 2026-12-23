#!/usr/bin/python3
# SPDX-FileCopyrightText: 2026 Shuya Yata
# SPDX-License-Identifier: BSD-3-Clause

FACE = {
    'happy': ('^     ^', r'\___/', ''),
    'sleepy': ('-     -', r'~~~~~', 'zzz'),
    'scared': ('>     <', r'/\/\/\/', '(汗)'),
    'surprised': ('.     .', r'O', '!!'),
    'bored': ('=     =', r'-----', '・・・'),
    'excited': ('*     *', r'\___/', '♪'),
}

BLINK_EYES = '-     -'
TALK_OPEN = 'o'
TALK_CLOSED = '---'

COLORS = {
    'happy': '\033[32m',
    'sleepy': '\033[34m',
    'scared': '\033[35m',
    'surprised': '\033[33m',
    'bored': '\033[90m',
    'excited': '\033[38;5;208m',
}
RESET = '\033[0m'


def make_face(emotion, eyes_closed=False, mouth_open=False, speech=''):
    eyes, mouth, extra = FACE.get(emotion, FACE['happy'])
    if eyes_closed:
        eyes = BLINK_EYES
    if speech != '':
        if mouth_open:
            mouth = TALK_OPEN
        else:
            mouth = TALK_CLOSED
    if speech != '':
        bubble = '    「' + speech + '」'
    else:
        bubble = ''
    lines = [
        bubble,
        ' .' + '-' * 13 + '.',
        ' |' + eyes.center(13) + '| ' + extra,
        ' |' + ' '*13 + '|',
        ' |' + mouth.center(13) +'|',
        " '" + '-' * 13 + "'",
    ]
    return lines


if __name__ == '__main__':
    for emotion in ['happy', 'sleepy', 'scared', 'surprised', 'bored', 'excited']:
        for line in make_face(emotion):
            print(COLORS[emotion] + line + RESET)

    for line in make_face('happy', eyes_closed=True):
        print(line)
    for line in make_face('happy', mouth_open=True, speech='こんにちは！'):
        print(line)
    for line in make_face('happy', mouth_open=False, speech='こんにちは！'):
        print(line)
