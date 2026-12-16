#!/bin/bash
BASE=/mnt/c/Users/gabzh/.config/freebuff-desktop/local-projects/7c2bf09b-26f1-4dd3-a394-af367ede9b6f
CTL="python3 $BASE/scripts/qemu-ctl.py"
$CTL combo alt f2
sleep 1
$CTL type "lg"
sleep 1
$CTL key ret
sleep 3
$CTL screenshot lg-01
bash "$BASE/scripts/wsl-preview.sh" lg-01
