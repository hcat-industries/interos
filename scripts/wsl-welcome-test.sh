#!/bin/bash
cd /mnt/c/Users/gabzh/.config/freebuff-desktop/local-projects/7c2bf09b-26f1-4dd3-a394-af367ede9b6f || exit 1
python3 -m py_compile welcome/interos-welcome.py && echo "py_compile ok"
ls -la /mnt/wslg/runtime-dir 2>/dev/null | head -3
export DISPLAY=:0
export WAYLAND_DISPLAY=wayland-0
export XDG_RUNTIME_DIR=/mnt/wslg/runtime-dir
timeout 6 python3 welcome/interos-welcome.py 2>&1 | head -20
code=${PIPESTATUS[0]}
echo "exit code: $code (124 = still running when timeout hit, good)"
