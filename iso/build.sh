#!/bin/bash
# Run live-build inside a Debian 13 (trixie) chroot.
# The prepared live-build configuration must be in /build.
set -euo pipefail
cd /build

export DEBIAN_FRONTEND=noninteractive
export LB_APT_HTTP_PROXY="${LB_APT_HTTP_PROXY:-}"

lb config \
  --mode debian \
  --distribution trixie \
  --architectures amd64 \
  --binary-images iso-hybrid \
  --debian-installer none \
  --archive-areas "main contrib non-free non-free-firmware" \
  --mirror-bootstrap "http://deb.debian.org/debian/" \
  --mirror-chroot "http://deb.debian.org/debian/" \
  --mirror-chroot-security "http://security.debian.org/debian-security/" \
  --mirror-binary "http://deb.debian.org/debian/" \
  --mirror-binary-security "http://security.debian.org/debian-security/" \
  --image-name "interos-dolomite" \
  --iso-application "InterOS" \
  --iso-preparer "Inter Computing (https://inter.hatcat.me)" \
  --iso-publisher "Inter Computing" \
  --iso-volume "InterOS 1.0 Dolomite" \
  --bootappend-live "boot=live components quiet locales=en_US.UTF-8 keyboard-layouts=us" \
  --bootloaders "syslinux,grub-efi" \
  --linux-flavours "amd64" \
  --compression "xz" \
  --memtest none \
  --apt-indices false

lb build
