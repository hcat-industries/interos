#!/bin/bash
B=/srv/interos-build/builder/build
C=$B/chroot
echo "== chroot checks"
cat $C/etc/os-release | head -3
ls $C/usr/share/gnome-shell/extensions/
ls $C/usr/share/glib-2.0/schemas/ | grep -i inter
ls -la $C/usr/share/glib-2.0/schemas/gschemas.compiled 2>/dev/null | awk '{print $5, $9}'
ls -la $C/etc/dconf/db/local 2>/dev/null
ls -la $C/usr/bin/interos-welcome $C/usr/bin/inter-dock-pin $C/usr/libexec/interos-welcome/create-user $C/etc/sudoers.d/interos-welcome 2>/dev/null
ls $C/etc/xdg/autostart/
ls $C/etc/skel/Documents $C/etc/skel/Pictures
ls $C/usr/share/pixmaps/ | grep -i inter
ls $C/etc/gdm3/daemon.conf 2>/dev/null && cat $C/etc/gdm3/daemon.conf
ls $C/usr/share/backgrounds/interos/
echo "== identity icon files"
ls $C/usr/share/gnome-shell/extensions/inter-identity-bar@intercomputing.org/
ls $C/usr/share/gnome-shell/extensions/inter-identity-bar@intercomputing.org/icons/
ls $C/usr/share/icons/hicolor/scalable/status/ | head
echo "== iso"
cp -f $B/interos-dolomite-amd64.hybrid.iso /srv/interos-build/interos-dolomite-1.0.0-beta1-amd64.iso
sha256sum /srv/interos-build/interos-dolomite-1.0.0-beta1-amd64.iso
ls -lh /srv/interos-build/*.iso
echo "== kernel/initrd present in iso?"
ls $B/binary/live/ | head
