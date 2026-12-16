# InterOS Development Beta 1.0.0 "Dolomite"

Release tag: `v1.0.0-beta1-dolomite`
Date: 16 December 2026
Made by **Inter Computing** — <https://inter.hatcat.me>

InterOS is a Debian-based operating system with the GNOME 48 desktop.

## Highlights

- **Debian 13 "trixie" + GNOME 48** live system (amd64), built with `live-build`.
- **Inter Dock** (fork of Dash to Dock, GPL-2.0), preinstalled and enabled:
  - **File pinning**: click *Show Apps* → *Pin File to Dock…*, or run
    `inter-dock-pin FILE`. Left-click opens the file, right-click offers
    *Open*, *Show in Files* and *Unpin from Dock*.
  - **Workspace icon**: opens the workspace switcher; right-click shows the
    workspace list.
- **Inter Identity Bar**: translucent top bar with the Inter logo and menu
  (About InterOS, Files, Settings, Inter.hatcat.me, Power Off…), the active
  application name, the clock and the system status.
- **InterOS Welcome**: first-run setup with a welcome screen, local account
  creation and a GitHub connection (browser sign-in with `gh`, skippable).
- **Inter look**: Inter font, red accent, light theme, window controls on
  the left, InterOS wallpapers (Dolomite, Red, Light), Inter logo in GDM,
  About and icons.

## Beta limits

- Live system only: this beta ISO does not include a disk installer yet.
- Based on Debian 13 with GNOME 48. Some Debian packages may still show
  Debian branding outside the InterOS surfaces.
- GitHub connection needs a network connection and the `gh` package (included).

## Verification

The ISO file is `interos-dolomite-1.0.0-beta1-amd64.iso` (about 1.9 GB).
Its SHA-256 checksum is listed in this release and in `dist/SHA256SUMS`.
Boot it in a VM (4 GB RAM or more, UEFI or BIOS) or write it to a USB drive.

## Credits and licence

- InterOS: GPL-3.0-or-later, © 2026 Inter Computing.
- Inter Dock: fork of Dash to Dock by Michele Gaio and contributors (GPL-2.0).
- Built on Debian GNU/Linux and GNOME.
