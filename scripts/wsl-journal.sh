#!/bin/bash
BASE=/mnt/c/Users/gabzh/.config/freebuff-desktop/local-projects/7c2bf09b-26f1-4dd3-a394-af367ede9b6f
CTL="python3 $BASE/scripts/qemu-ctl.py"
$CTL combo ctrl c
sleep 0.5
$CTL release
$CTL type "journalctl --user -b -u org.gnome.Shell@wayland.service --no-pager | tail -30"
sleep 1
$CTL key ret
sleep 6
$CTL screenshot pin-04
bash "$BASE/scripts/wsl-preview.sh" pin-04
