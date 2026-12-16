#!/bin/bash
CTL="python3 /mnt/c/Users/gabzh/.config/freebuff-desktop/local-projects/7c2bf09b-26f1-4dd3-a394-af367ede9b6f/scripts/qemu-ctl.py"
$CTL type "terminal"
sleep 1
$CTL key ret
sleep 4
$CTL type "journalctl --user -b -u org.gnome.Shell@wayland.service --no-pager | grep -i -E 'dock|identity|error|exception' | head -25"
sleep 0.5
$CTL key ret
sleep 2
$CTL screenshot term-10
