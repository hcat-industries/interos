#!/bin/bash
# Copy the InterOS source trees and branding assets into the live-build config.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DEST="$ROOT/iso/config/includes.chroot"
cd "$ROOT"

# Start from the static includes (dconf, os-release, skel files, ...).
rm -rf "$DEST"
mkdir -p "$DEST"
cp -a "$ROOT/iso/static-includes/." "$DEST/"

echo "== Inter Dock extension"
EXT="$DEST/usr/share/gnome-shell/extensions/inter-dock@intercomputing.org"
rm -rf "$EXT"
mkdir -p "$EXT"
cp inter-dock/*.js inter-dock/metadata.json inter-dock/stylesheet.css \
   inter-dock/Settings.ui inter-dock/COPYING "$EXT/"
cp -r inter-dock/dependencies "$EXT/"
mkdir -p "$DEST/usr/share/glib-2.0/schemas"
cp inter-dock/schemas/org.gnome.shell.extensions.inter-dock.gschema.xml \
   "$DEST/usr/share/glib-2.0/schemas/"
mkdir -p "$DEST/usr/bin"
cp inter-dock/helpers/inter-dock-pin "$DEST/usr/bin/inter-dock-pin"

echo "== Inter Identity Bar extension"
EXT2="$DEST/usr/share/gnome-shell/extensions/inter-identity-bar@intercomputing.org"
rm -rf "$EXT2"
mkdir -p "$EXT2"
cp inter-identity-bar/extension.js inter-identity-bar/metadata.json \
   inter-identity-bar/stylesheet.css "$EXT2/"
cp -r inter-identity-bar/icons "$EXT2/"

echo "== InterOS Welcome"
mkdir -p "$DEST/usr/bin" "$DEST/usr/libexec/interos-welcome" \
         "$DEST/etc/xdg/autostart"
cp welcome/interos-welcome.py "$DEST/usr/bin/interos-welcome"
cp welcome/interos-welcome-autostart "$DEST/usr/bin/interos-welcome-autostart"
cp welcome/create-user "$DEST/usr/libexec/interos-welcome/create-user"
cp welcome/interos-welcome.desktop "$DEST/etc/xdg/autostart/interos-welcome.desktop"

echo "== Installer (Calamares with InterOS branding)"
rm -rf "$DEST/etc/calamares"
mkdir -p "$DEST/etc/calamares/branding/interos" \
         "$DEST/usr/share/applications" \
         "$DEST/usr/libexec/interos"
cp -r installer/calamares/modules "$DEST/etc/calamares/"
cp installer/calamares/settings.conf "$DEST/etc/calamares/"
cp installer/calamares/branding/interos/branding.desc \
   installer/calamares/branding/interos/show.qml \
   "$DEST/etc/calamares/branding/interos/"
cp branding/calamares/logo.png \
   "$DEST/etc/calamares/branding/interos/logo.png"
cp branding/calamares/logo-white.png \
   "$DEST/etc/calamares/branding/interos/logo-white.png"
cp branding/calamares/slide-1.jpg \
   branding/calamares/slide-2.jpg \
   branding/calamares/slide-3.jpg \
   "$DEST/etc/calamares/branding/interos/"
cp installer/interos-install "$DEST/usr/bin/interos-install"
cp installer/interos-install.desktop \
   "$DEST/usr/share/applications/interos-install.desktop"
cp installer/interos-install-cleanup \
   "$DEST/usr/libexec/interos/install-cleanup"

echo "== GRUB theme (inter-grub)"
mkdir -p "$DEST/usr/share/grub/themes/interos"
cp inter-grub/theme.txt \
   inter-grub/background.jpg \
   "$DEST/usr/share/grub/themes/interos/" 2>/dev/null || \
  { mkdir -p "$DEST/usr/share/grub/themes/interos"; \
    cp branding/wallpapers/interos-red.jpg \
       "$DEST/usr/share/grub/themes/interos/background.jpg"; }

# Branding: icons and wallpapers
mkdir -p "$DEST/usr/share/icons" "$DEST/usr/share/pixmaps" \
         "$DEST/usr/share/backgrounds/interos"
cp -r branding/icons/hicolor "$DEST/usr/share/icons/"
cp branding/pixmaps/interos-logo.png branding/pixmaps/interos-logo-white.png \
   "$DEST/usr/share/pixmaps/"
cp branding/wallpapers/interos-dolomite.jpg \
   branding/wallpapers/interos-red.jpg \
   branding/wallpapers/interos-light.jpg \
   "$DEST/usr/share/backgrounds/interos/"
cp branding/gdm/interos-gdm-background.jpg \
   "$DEST/usr/share/backgrounds/interos/interos-gdm.jpg"

echo "== Skel files"
mkdir -p "$DEST/etc/skel/Pictures"
cp branding/wallpapers/interos-dolomite.jpg \
   "$DEST/etc/skel/Pictures/InterOS Dolomite.jpg"

echo "prepare-iso done"
