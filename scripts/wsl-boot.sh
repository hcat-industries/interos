#!/bin/bash
# Wait for the boot menu, press Enter, then wait for the desktop.
CTL="python3 /mnt/c/Users/gabzh/.config/freebuff-desktop/local-projects/7c2bf09b-26f1-4dd3-a394-af367ede9b6f/scripts/qemu-ctl.py"
for i in $(seq 1 20); do [ -S /tmp/interos-qmp.sock ] && break; sleep 1; done
sleep 8
$CTL key ret
sleep 50
$CTL screenshot boot2-01
