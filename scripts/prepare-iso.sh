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

echo "== Branding: icons and wallpapers"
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
