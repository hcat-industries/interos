#!/bin/bash
set -e
export DEBIAN_FRONTEND=noninteractive
apt-get update -qq
apt-get install -y -qq live-build debootstrap qemu-system-x86 qemu-utils xorriso isolinux syslinux-common syslinux-efi imagemagick python3-pil git curl ca-certificates python3-gi gir1.2-gtk-4.0 gir1.2-adw-1 libadwaita-1-0 >/tmp/apt-install.log 2>&1 || { tail -30 /tmp/apt-install.log; exit 1; }
echo "INSTALLED OK"
lb --version 2>&1 | head -1
qemu-system-x86_64 --version | head -1
convert -version | head -1
echo "/dev/kvm: $(test -e /dev/kvm && echo present || echo missing)"
