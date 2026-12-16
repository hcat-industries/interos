#!/bin/bash
# Fast repack: copy the current workspace inter-dock/inter-identity-bar/welcome files
# into the existing build chroot, then rebuild only the binary stage (squashfs + ISO).
set -euo pipefail
PROJECT=/mnt/c/Users/gabzh/.config/freebuff-desktop/local-projects/7c2bf09b-26f1-4dd3-a394-af367ede9b6f
ROOTFS=/srv/interos-build/builder
EXT="$ROOTFS/build/chroot/usr/share/gnome-shell/extensions/inter-dock@intercomputing.org"
EXT2="$ROOTFS/build/chroot/usr/share/gnome-shell/extensions/inter-identity-bar@intercomputing.org"

cp -f "$PROJECT"/inter-dock/*.js "$PROJECT"/inter-dock/stylesheet.css "$PROJECT"/inter-dock/metadata.json "$EXT/" 2>/dev/null || true
rm -f "$EXT"/*.js
cp -f "$PROJECT"/inter-dock/*.js "$EXT/"
cp -f "$PROJECT"/inter-dock/stylesheet.css "$PROJECT"/inter-dock/metadata.json "$PROJECT"/inter-dock/Settings.ui "$PROJECT"/inter-dock/COPYING "$EXT/"
rm -rf "$EXT/dependencies"
cp -r "$PROJECT/inter-dock/dependencies" "$EXT/"
cp -f "$PROJECT"/inter-dock/schemas/org.gnome.shell.extensions.inter-dock.gschema.xml "$ROOTFS/build/chroot/usr/share/glib-2.0/schemas/"
chroot "$ROOTFS" glib-compile-schemas /usr/share/glib-2.0/schemas || true
cp -f "$PROJECT"/inter-identity-bar/extension.js "$PROJECT"/inter-identity-bar/metadata.json "$PROJECT"/inter-identity-bar/stylesheet.css "$EXT2/"
rm -rf "$EXT2/icons"; cp -r "$PROJECT/inter-identity-bar/icons" "$EXT2/"
cp -f "$PROJECT/welcome/interos-welcome.py" "$ROOTFS/build/chroot/usr/bin/interos-welcome"
chmod 755 "$ROOTFS/build/chroot/usr/bin/interos-welcome"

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

chroot "$ROOTFS" /bin/bash -c 'cd /build && rm -rf binary && lb binary' > /srv/interos-build/lb-binary.log 2>&1 || {
    echo "lb binary FAILED"; tail -25 /srv/interos-build/lb-binary.log; exit 1
}
ls -lh "$ROOTFS/build"/*.iso
cp -f "$ROOTFS/build/interos-dolomite-amd64.hybrid.iso" /srv/interos-build/interos-dolomite-1.0.0-beta1-amd64.iso
sha256sum /srv/interos-build/interos-dolomite-1.0.0-beta1-amd64.iso
