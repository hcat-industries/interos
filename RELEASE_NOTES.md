# InterOS 1.0.0 Dolomite Developer Preview

Release tag: `v1.0.0-dp1-dolomite`
Date: 17 December 2026
Made by **Inter Computing** — <https://inter.hatcat.me>

InterOS is a Debian-based operating system with the GNOME 48 desktop.

## Highlights

- **Debian 13 "trixie" + GNOME 48** live system (amd64), built with `live-build`.
- **Inter Dock** (fork of Dash to Dock, GPL-2.0), preinstalled and enabled:
  - **File pinning**: click *Show Apps* → *Pin File to Dock…*, or run
    `inter-dock-pin FILE`. Left-click opens the file, right-click offers
    *Open*, *Show in Files* and *Unpin from Dock*.
- **Inter Identity Bar**: white Inter logo and menu button in the top bar,
  red menu header with About InterOS, Files, Settings and Power Off.
- **Install InterOS**: Calamares-based installer available from the dock;
  flow: Welcome → Location (language) → Keyboard → Partitions → Users
  (account) → Summary → Install → Finish.
- **InterOS Welcome**: Welcome → How it works → Customize the OS → Done.
  No GitHub step and no account creation in the live session.
- **Inter look**: Inter font, red accent, light theme, window controls on the
  left, only InterOS wallpapers (Dolomite, InterOS Light, InterOS Red).
- **Trimmed app list**: Firefox, Files, Software, Terminal, Text Editor,
  Calculator, Help, Settings, plus the utilities and drivers in the
  Utilities and System folders. LibreOffice, Image Viewer, Calendar, Clocks,
  Weather, Maps, Contacts and other extra GNOME apps are removed.
- Live user "InterOS Live User", device name `interos`, OS name
  "InterOS 1.0.0 Dolomite Developer Preview".
- **InterOS boot menu**: red InterOS splash and menu for BIOS and UEFI boot.
- **First-boot Welcome fix**: InterOS Welcome starts on the Welcome page with
  the bottom dock on first boot, also after a disk install.

## Current limits

- Based on Debian 13 with GNOME 48. Some Debian packages may still show
  Debian branding outside the InterOS code.

## ISO

- File: `interos-dolomite-1.0.0-beta1-amd64.iso` (about 1.7 GB)
- SHA-256: `999d3d835cd4a364b32ee64afe84542f222072854394c2c670ba47994a10360f`
- Checksum file in the repository: `dist/SHA256SUMS`

Boot it in a VM (4 GB RAM or more, UEFI or BIOS) or write it to a USB drive.

## Credits and licence

- InterOS: GPL-3.0-or-later, © 2026 Inter Computing.
- Inter Dock: fork of Dash to Dock by Michele Gaio and contributors (GPL-2.0).
- Built on Debian GNU/Linux and GNOME.
