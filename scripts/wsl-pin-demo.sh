#!/bin/bash
BASE=/mnt/c/Users/gabzh/.config/freebuff-desktop/local-projects/7c2bf09b-26f1-4dd3-a394-af367ede9b6f
CTL="python3 $BASE/scripts/qemu-ctl.py"
$CTL key meta_l
sleep 1
$CTL type "terminal"
sleep 1
$CTL key ret
sleep 3
$CTL type "inter-dock-pin \"/home/user/Documents/InterOS Roadmap.txt\""
sleep 0.5
$CTL key ret
sleep 2
$CTL screenshot pin-01
bash "$BASE/scripts/wsl-preview.sh" pin-01
