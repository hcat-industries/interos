#!/bin/bash
# Boot InterOS in QEMU/KVM and show the window on the Windows desktop (WSLg).
set -e
ISO="${1:-/srv/interos-build/interos-dolomite-1.0.0-beta1-amd64.iso}"
export DISPLAY="${DISPLAY:-:0}"
export WAYLAND_DISPLAY="${WAYLAND_DISPLAY:-wayland-0}"
export XDG_RUNTIME_DIR="${XDG_RUNTIME_DIR:-/mnt/wslg/runtime-dir}"

rm -f /tmp/interos-qmp.sock

exec qemu-system-x86_64 \
  -name "InterOS 1.0 Dolomite" \
  -enable-kvm -cpu host -smp 4 -m 4096 \
  -machine q35 \
  -vga none \
  -device VGA,xres=1920,yres=1080,vgamem_mb=64 \
  -device qemu-xhci \
  -device usb-tablet \
  -nic user,model=virtio-net-pci \
  -display gtk \
  -serial file:/tmp/interos-serial.log \
  -monitor none \
  -qmp unix:/tmp/interos-qmp.sock,server=on,wait=off \
  -cdrom "$ISO" \
  -boot d
