#!/bin/bash
# Fill the InterOS Welcome account page and submit it.
BASE=/mnt/c/Users/gabzh/.config/freebuff-desktop/local-projects/7c2bf09b-26f1-4dd3-a394-af367ede9b6f
CTL="python3 $BASE/scripts/qemu-ctl.py"
$CTL click 960 337
sleep 0.5
$CTL type "Ada Lovelace"
sleep 0.5
$CTL click 915 399
sleep 0.5
$CTL type "ada"
sleep 0.5
$CTL click 900 450
sleep 0.5
$CTL type "dolomite"
sleep 0.5
$CTL click 900 502
sleep 0.5
$CTL type "dolomite"
sleep 0.5
$CTL screenshot welcome-09
bash "$BASE/scripts/wsl-preview.sh" welcome-09
