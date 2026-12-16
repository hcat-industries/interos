#!/usr/bin/env python3
"""Tiny QMP client for the InterOS VM: screenshots, clicks, keys, typing.

Run inside WSL (as root):
  python3 qemu-ctl.py screenshot NAME
  python3 qemu-ctl.py click X Y [--right]
  python3 qemu-ctl.py move X Y
  python3 qemu-ctl.py key QCODE
  python3 qemu-ctl.py type "some text"
  python3 qemu-ctl.py qmp '{"execute": "..."}'
"""
import json
import socket
import sys
import time
from pathlib import Path

from PIL import Image

SOCK = '/tmp/interos-qmp.sock'
SHOT = '/tmp/interos-shot.ppm'
OUT = Path('/mnt/c/Users/gabzh/.config/freebuff-desktop/local-projects/'
           '7c2bf09b-26f1-4dd3-a394-af367ede9b6f/screenshots')

# Guest screen size (updated from the last screendump).
SCREEN_W = 1920
SCREEN_H = 1080


def refresh_size(q):
    """Read the current framebuffer size from a screendump."""
    global SCREEN_W, SCREEN_H
    q.cmd('screendump', {'filename': SHOT})
    time.sleep(0.15)
    with open(SHOT, 'rb') as f:
        magic = f.readline().strip()
        line = f.readline().strip()
        if magic == b'P6' and line:
            parts = line.split()
            if len(parts) >= 2:
                SCREEN_W, SCREEN_H = int(parts[0]), int(parts[1])

QCODE = {
    ' ': 'spc', '-': 'minus', '.': 'dot', '/': 'slash', ',': 'comma',
    ';': 'semicolon', "'": 'apostrophe', '_': 'shift-minus',
    ':': 'shift-semicolon', '!': 'shift-1', '?': 'shift-slash',
    '@': 'shift-2', '#': 'shift-3', '$': 'shift-4', '%': 'shift-5',
    '&': 'shift-7', '*': 'shift-8', '(': 'shift-9', ')': 'shift-0',
    '+': 'shift-equal', '=': 'equal', '\n': 'ret',
    '|': 'shift-backslash', '>': 'shift-dot', '<': 'shift-comma',
    '"': 'shift-apostrophe', '[': 'bracket_left', ']': 'bracket_right',
    '{': 'shift-bracket_left', '}': 'shift-bracket_right',
}


class QMP:
    def __init__(self):
        self.s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self.s.settimeout(10)
        self.s.connect(SOCK)
        self.f = self.s.makefile('rwb')
        self._read()  # greeting
        self.cmd('qmp_capabilities')

    def _read(self):
        while True:
            line = self.f.readline()
            if not line:
                raise RuntimeError('QMP closed')
            msg = json.loads(line)
            if 'event' in msg:
                continue
            return msg

    def cmd(self, execute, arguments=None):
        req = {'execute': execute}
        if arguments:
            req['arguments'] = arguments
        self.f.write((json.dumps(req) + '\n').encode())
        self.f.flush()
        msg = self._read()
        if 'error' in msg:
            raise RuntimeError(f'{execute}: {msg["error"]}')
        return msg.get('return')

    def event(self, events):
        return self.cmd('input-send-event', {'events': events})


def move(q, x, y):
    ax = max(0, min(32767, int(x * 32767 / SCREEN_W)))
    ay = max(0, min(32767, int(y * 32767 / SCREEN_H)))
    q.event([
        {'type': 'abs', 'data': {'axis': 'x', 'value': ax}},
        {'type': 'abs', 'data': {'axis': 'y', 'value': ay}},
    ])


def click(q, x, y, right=False):
    move(q, x, y)
    time.sleep(0.15)
    button = 'right' if right else 'left'
    q.event([
        {'type': 'btn', 'data': {'down': True, 'button': button}},
    ])
    time.sleep(0.08)
    q.event([
        {'type': 'btn', 'data': {'down': False, 'button': button}},
    ])


def key_down(q, code):
    q.event([{'type': 'key', 'data': {
        'down': True, 'key': {'type': 'qcode', 'data': code}}}])
    time.sleep(0.04)
    q.event([{'type': 'key', 'data': {
        'down': False, 'key': {'type': 'qcode', 'data': code}}}])


def type_text(q, text):
    for ch in text:
        shift = False
        if ch in QCODE:
            code = QCODE[ch]
            if code.startswith('shift-'):
                shift = True
                code = code[6:]
        elif ch.isupper():
            code = ch.lower()
            shift = True
        else:
            code = ch
        if shift:
            q.event([{'type': 'key', 'data': {
                'down': True, 'key': {'type': 'qcode', 'data': 'shift'}}}])
        key_down(q, code)
        if shift:
            q.event([{'type': 'key', 'data': {
                'down': False, 'key': {'type': 'qcode', 'data': 'shift'}}}])
        time.sleep(0.03)


def screenshot(q, name):
    OUT.mkdir(exist_ok=True)
    q.cmd('screendump', {'filename': SHOT})
    time.sleep(0.2)
    im = Image.open(SHOT)
    dst = OUT / f'{name}.png'
    im.save(dst)
    print(f'screenshot {dst} {im.size}')


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 1
    cmd = sys.argv[1]
    args = sys.argv[2:]
    q = QMP()
    if cmd in ('click', 'move'):
        refresh_size(q)
    if cmd == 'screenshot':
        screenshot(q, args[0] if args else 'screen')
    elif cmd == 'click':
        right = '--right' in args
        nums = [int(a) for a in args if not a.startswith('--')]
        click(q, nums[0], nums[1], right=right)
    elif cmd == 'move':
        move(q, int(args[0]), int(args[1]))
    elif cmd == 'key':
        key_down(q, args[0])
    elif cmd == 'release':
        for code in ('shift', 'ctrl', 'alt', 'meta_l', 'meta_r'):
            q.event([{'type': 'key', 'data': {
                'down': False, 'key': {'type': 'qcode', 'data': code}}}])
    elif cmd == 'combo':
        mod, code = args[0], args[1]
        q.event([{'type': 'key', 'data': {
            'down': True, 'key': {'type': 'qcode', 'data': mod}}}])
        key_down(q, code)
        q.event([{'type': 'key', 'data': {
            'down': False, 'key': {'type': 'qcode', 'data': mod}}}])
    elif cmd == 'scroll':
        # scroll N [up]  -> N wheel steps down (or up)
        n = int(args[0]) if args else 1
        button = 'wheel-up' if len(args) > 1 and args[1] == 'up' else 'wheel-down'
        for _ in range(n):
            q.event([{'type': 'btn', 'data': {'down': True, 'button': button}}])
            time.sleep(0.03)
            q.event([{'type': 'btn', 'data': {'down': False, 'button': button}}])
            time.sleep(0.05)
    elif cmd == 'type':
        type_text(q, args[0])
    elif cmd == 'size':
        print(json.dumps(q.cmd('query-' + args[0]) if args else q.cmd('query-status')))
    elif cmd == 'qmp':
        print(json.dumps(q.cmd(args[0], json.loads(args[1]) if len(args) > 1 else None)))
    else:
        print(__doc__)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
