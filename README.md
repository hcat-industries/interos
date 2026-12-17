# InterOS

**InterOS 1.0.0 Dolomite Developer Preview** — a calm, open operating system
based on Debian 13 with the GNOME 48 desktop.

Made by **Inter Computing** — <https://inter.hatcat.me>

![InterOS Dolomite wallpaper](branding/wallpapers/interos-dolomite.jpg)

## Download the ISO

- File: `interos-dolomite-1.0.0-beta1-amd64.iso` (about 1.7 GB)
- SHA-256: `999d3d835cd4a364b32ee64afe84542f222072854394c2c670ba47994a10360f`
- Checksum file: `dist/SHA256SUMS`
- GitHub release: <https://github.com/hcat-industries/interos/releases/tag/v1.0.0-dp1-dolomite>

## What is in this repository

| Path | What it is |
| --- | --- |
| `branding/` | Logos, wallpapers, icons and GDM artwork made from the InterOS artwork. |
| `inter-identity-bar/` | **Inter Identity Bar**, a GNOME Shell 48 extension: the InterOS top bar with the Inter menu, the active app name, the clock and the system status. |
| `welcome/` | **InterOS Welcome**, a GTK4 / libadwaita first-run app: Welcome → How it works → Customize the OS → Done. |
| `iso/` | live-build configuration for the Debian 13 + GNOME 48 live ISO. |
| `scripts/` | Helper scripts to rebuild the branding and the ISO. |

The dock is in its own repository: [inter-dock](https://github.com/hcat-industries/inter-dock)
— a fork of Dash to Dock with **pinned files** and a **workspace icon**.

## Features

- Debian 13 "trixie" base with GNOME 48.
- **Inter Dock**: preinstalled and enabled by default. Fork of Dash to Dock
  (GPL-2.0) with:
  - **File pinning**: click the Show Apps button → *Pin File to Dock…*, or
    run `inter-dock-pin ~/Documents/file.pdf`. Click a pinned file to open
    it; right-click to open it in Files or unpin it.
  - **Workspace icon**: opens the workspace switcher; right-click shows the
    workspace list.
- **Inter Identity Bar**: translucent top bar with the Inter logo and menu
  (About, Files, Settings, website, power off) and the active app name.
- **InterOS Welcome**: first-run flow: Welcome → How it works → Customize
  the OS → Done. No GitHub step and no account creation in the live session.
- **Install InterOS**: Calamares-based installer launched from the dock;
  Welcome → Location (language) → Keyboard → Partitions → Users (account)
  → Summary → Install → Finish.
- Inter look: Inter font, red accent colour, light clean theme, rounded
  windows controls on the left, Dolomite wallpapers, Inter logo in GDM,
  About and icons.

## Build the ISO

Requirements: Debian 13 (trixie) with `live-build`, or a Debian 13 chroot.

```bash
bash scripts/prepare-iso.sh        # copy extensions, app, branding into iso/config
cd iso && ./build.sh               # lb config + lb build (about 30–60 min)
```

On WSL, `scripts/wsl-build-iso.sh` does the same inside a Debian 13 chroot.

Output: `interos-dolomite-amd64.hybrid.iso` (InterOS 1.0 Dolomite).

To boot the ISO in a QEMU/KVM virtual machine with a 1920×1080 display:

```bash
bash scripts/qemu-run.sh /path/to/interos-dolomite-amd64.hybrid.iso
```

## Install the components on Debian 13 / GNOME 48

```bash
# Inter Dock
make -C inter-dock install          # system-wide (requires root), or `make install` for the user
sudo cp inter-dock/helpers/inter-dock-pin /usr/bin/

# Inter Identity Bar
sudo mkdir -p /usr/share/gnome-shell/extensions/inter-identity-bar@intercomputing.org
sudo cp -r inter-identity-bar/* /usr/share/gnome-shell/extensions/inter-identity-bar@intercomputing.org/
```

## Version

- Product name: **InterOS 1.0.0 Dolomite Developer Preview**
- Short version: **1.0 Dolomite**
- Codename: `dolomite`
- Release tag: `v1.0.0-dp1-dolomite`

## Credits and licence

- InterOS: GPL-3.0-or-later, © 2026 Inter Computing.
- Inter Dock: fork of [Dash to Dock](https://github.com/micheleg/dash-to-dock)
  by Michele Gaio and contributors, GPL-2.0. See `inter-dock/COPYING`.
- Wallpapers: Dolomite photo and Inter artwork provided by Inter Computing.
- GNOME and Debian are trademarks of their respective projects.
