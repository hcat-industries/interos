#!/bin/bash
cd /mnt/c/Users/gabzh/.config/freebuff-desktop/local-projects/7c2bf09b-26f1-4dd3-a394-af367ede9b6f || exit 1
export DISPLAY=:0
export WAYLAND_DISPLAY=wayland-0
export XDG_RUNTIME_DIR=/mnt/wslg/runtime-dir
mkdir -p screenshots
pkill -f interos-welcome.py 2>/dev/null
sleep 1
nohup python3 welcome/interos-welcome.py >/tmp/welcome-app.log 2>&1 &
sleep 5
import -display :0 -window root screenshots/wsl-welcome.png 2>/tmp/import.log || { cat /tmp/import.log; }
ls -la screenshots/wsl-welcome.png 2>/dev/null
tail -5 /tmp/welcome-app.log
