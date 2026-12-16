#!/bin/bash
# Rebuild the InterOS ISO from scratch with the current iso/config tree.
set -euo pipefail
PROJECT=/mnt/c/Users/gabzh/.config/freebuff-desktop/local-projects/7c2bf09b-26f1-4dd3-a394-af367ede9b6f
ROOTFS=/srv/interos-build/builder

cd "$PROJECT"
bash scripts/prepare-iso.sh >/dev/null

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

# Update the config tree inside the builder chroot.
rm -rf "$ROOTFS/build/config"
cp -a "$PROJECT/iso/config" "$ROOTFS/build/config"
cp -f "$PROJECT/iso/build.sh" "$ROOTFS/build/build.sh"
find "$ROOTFS/build/config" "$ROOTFS/build/build.sh" -type f \( -name '*.sh' -o -name '*.hook.chroot' -o -name 'inter-dock-pin' -o -name 'interos-welcome' -o -name 'interos-welcome-autostart' -o -name 'create-user' \) -exec sed -i 's/\r$//' {} +

chroot "$ROOTFS" /bin/bash -c 'cd /build && lb clean >/dev/null 2>&1 || true; ./build.sh' > /srv/interos-build/lb-build.log 2>&1 || {
    echo "lb build FAILED"; tail -25 /srv/interos-build/lb-build.log; exit 1
}
ls -lh "$ROOTFS/build"/*.iso
cp -f "$ROOTFS/build/interos-dolomite-amd64.hybrid.iso" /srv/interos-build/interos-dolomite-1.0.0-beta1-amd64.iso
sha256sum /srv/interos-build/interos-dolomite-1.0.0-beta1-amd64.iso
