#!/bin/bash
# Submit the Create Account button and screenshot the result.
BASE=/mnt/c/Users/gabzh/.config/freebuff-desktop/local-projects/7c2bf09b-26f1-4dd3-a394-af367ede9b6f
CTL="python3 $BASE/scripts/qemu-ctl.py"
$CTL click 958 568
sleep 4
$CTL screenshot welcome-10
bash "$BASE/scripts/wsl-preview.sh" welcome-10
