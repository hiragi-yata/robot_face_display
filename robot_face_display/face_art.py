#!/usr/bin/python3
# SPDX-FileCopyrightText: 2026 Shuya Yata
# SPDX-License-Identifier: BSD-3-Clause

FACE = {
    'happy': ('^     ^', r'\___/', ''),
    'sleepy': ('-     -', r'~~~~~', ' zzz'),
    'scared': ('>     <', r'/\/\/\/', ' (汗)'),
    'surprised': ('.     .', r'o', ' !!'),
    'bored': ('=     =', r'-----', ' ・・・'),
    'excited': ('*     *', r'\___/', ' ♪'),

}


def make_face(emotion):
    eyes, mouth, extra = FACE.get(emotion, FACE['happy'])
    lines = [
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
            print(line)
