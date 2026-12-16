#!/bin/bash
# usage: wsl-lg-eval.sh "js" shotname
BASE=/mnt/c/Users/gabzh/.config/freebuff-desktop/local-projects/7c2bf09b-26f1-4dd3-a394-af367ede9b6f
CTL="python3 $BASE/scripts/qemu-ctl.py"
$CTL type "$1"
sleep 0.7
$CTL key ret
sleep 3
$CTL screenshot "$2"
bash "$BASE/scripts/wsl-preview.sh" "$2"
