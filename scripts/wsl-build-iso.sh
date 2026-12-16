#!/bin/bash
# Build the InterOS live ISO in a Debian 13 (trixie) chroot on WSL.
set -euo pipefail

PROJECT=/mnt/c/Users/gabzh/.config/freebuff-desktop/local-projects/7c2bf09b-26f1-4dd3-a394-af367ede9b6f
BUILD=/srv/interos-build
ROOTFS=$BUILD/builder

mkdir -p "$BUILD"

if [ ! -f "$ROOTFS/etc/debian_version" ]; then
    echo "== debootstrap trixie into $ROOTFS"
    mkdir -p "$ROOTFS"
    debootstrap --variant=minbase trixie "$ROOTFS" http://deb.debian.org/debian/ \
        >/tmp/debootstrap.log 2>&1 || { tail -20 /tmp/debootstrap.log; exit 1; }
fi

# Mount pseudo filesystems for the chroot.
for fs in dev proc sys; do
    if ! mountpoint -q "$ROOTFS/$fs"; then
        case $fs in
            dev)  mount --bind /dev "$ROOTFS/dev" ;;
            proc) mount -t proc proc "$ROOTFS/proc" ;;
            sys)  mount -t sysfs sys "$ROOTFS/sys" ;;
        esac
    fi
done
cp -f /etc/resolv.conf "$ROOTFS/etc/resolv.conf"

echo "== install build tools in chroot"
chroot "$ROOTFS" /bin/bash -c '
set -e
export DEBIAN_FRONTEND=noninteractive
if [ ! -f /usr/bin/lb ]; then
  apt-get update -qq
  apt-get install -y -qq live-build debootstrap xorriso isolinux syslinux-common \
      syslinux-efi grub-pc-bin grub-efi-amd64-bin mtools dosfstools squashfs-tools \
      xz-utils ca-certificates >/tmp/chroot-tools.log 2>&1 || { tail -20 /tmp/chroot-tools.log; exit 1; }
fi
lb --version
' || { echo "chroot tool install failed"; exit 1; }

echo "== copy live-build configuration into chroot"
rm -rf "$ROOTFS/build"
mkdir -p "$ROOTFS/build"
cp -a "$PROJECT/iso/." "$ROOTFS/build/"
chmod +x "$ROOTFS/build/build.sh"
# Convert CRLF line endings if any.
find "$ROOTFS/build" -type f \( -name '*.sh' -o -name '*.hook.chroot' -o -name 'inter-dock-pin' \) -exec sed -i 's/\r$//' {} +

echo "== clean stale chroot stages? (keep cached)"
echo "== run lb build"
chroot "$ROOTFS" /bin/bash -c 'cd /build && ./build.sh' > "$BUILD/lb-build.log" 2>&1 || {
    echo "lb build FAILED; last lines:"
    tail -40 "$BUILD/lb-build.log"
    exit 1
}

echo "== build finished"
ls -lh "$ROOTFS/build"/*.iso
