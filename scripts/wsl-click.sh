#!/bin/bash
# usage: wsl-click.sh X Y SHOT [--right]  -> clicks, waits, screenshots, makes preview
BASE=/mnt/c/Users/gabzh/.config/freebuff-desktop/local-projects/7c2bf09b-26f1-4dd3-a394-af367ede9b6f
CTL="python3 $BASE/scripts/qemu-ctl.py"
$CTL click "$1" "$2" $4
sleep 2
$CTL screenshot "$3"
bash "$BASE/scripts/wsl-preview.sh" "$3"
