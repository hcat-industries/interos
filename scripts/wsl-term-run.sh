#!/bin/bash
# usage: wsl-term-run.sh "command" shotname   (waits for typing to finish)
BASE=/mnt/c/Users/gabzh/.config/freebuff-desktop/local-projects/7c2bf09b-26f1-4dd3-a394-af367ede9b6f
CTL="python3 $BASE/scripts/qemu-ctl.py"
$CTL type "$1"
sleep 1
$CTL key ret
sleep 4
$CTL screenshot "$2"
bash "$BASE/scripts/wsl-preview.sh" "$2"
