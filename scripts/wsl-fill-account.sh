#!/bin/bash
BASE=/mnt/c/Users/gabzh/.config/freebuff-desktop/local-projects/7c2bf09b-26f1-4dd3-a394-af367ede9b6f
CTL="python3 $BASE/scripts/qemu-ctl.py"
$CTL type "Ada Lovelace"
sleep 0.5
$CTL click 915 392
sleep 0.5
$CTL type "ada"
sleep 0.5
$CTL click 900 448
sleep 0.5
$CTL type "interos123"
sleep 0.5
$CTL click 900 502
sleep 0.5
$CTL type "interos123"
sleep 0.7
$CTL screenshot welcome-03
bash "$BASE/scripts/wsl-preview.sh" welcome-03
