# InterOS 1.0.0 "Dolomite" — change plan

Product name: **InterOS 1.0.0 Dolomite Developer Preview** (live + install path).
Made by Inter Computing — the website link appears only in Settings and Help.

## Phase 1 — Look and branding fixes (no new apps)

1. **Top bar (Inter Identity Bar)**
   - White logo in the dark top bar (was dark on dark).
   - White clock, date and status icons in the top bar (was dark on dark).
   - Menu popover header: red panel with white logo and white text (was white on white).
   - Remove the "Inter.hatcat.me" menu item. Menu keeps: About InterOS, Files, Settings, Power Off.
2. **Wallpapers**
   - Default wallpaper: `interos-red.jpg` (InterOS Red).
   - Keep only the InterOS wallpapers made by us: Red, Dolomite, Light.
   - Remove all GNOME and Debian wallpapers (`/usr/share/backgrounds/gnome`, `debian`, `wallpapers` packages) and the old XML entries.
3. **Dock**
   - Remove the workspace icon from the dock (`show-workspace-icon=false`, do not build the extra item).
4. **Debian logos**
   - Replace Debian logos in Settings → About / System (distro logo, `gnome-control-center` info, `os-release` LOGO, pixmaps).
   - Keep one line "Debian based" in Settings → About (Advanced) and nowhere else.
5. **Apps to keep**
   - Firefox, Files (Nautilus), Terminal, Software, Calculator, Text Editor ("Notepad"), Settings, drivers/utilities (Printers, Disks, etc. from the driver set), InterMarket, Install InterOS, Help.
   - Remove: Calendar, Clocks, Weather, Maps, Cheese, Contacts, Todo, and other GNOME demo apps; remove their launchers from the app grid.
6. **Live user name**
   - Display name "InterOS Live User" instead of "Debian Live User" (GDM, About, Settings).

## Phase 2 — InterOS Welcome app (new flow)

Replace the current welcome → account → GitHub flow with:

1. **Welcome** — logo, product name, Get Started.
2. **How it works** — a short guide: powered by Debian, GNOME 48, Inter Dock, Inter Identity Bar, InterMarket, Install InterOS.
3. **Customize the OS** — a few choices (wallpaper Red / Dolomite / Light, dock position, accent) applied directly.
4. No GitHub step. No account creation in the live session.
5. **Account creation belongs to the first-time GNOME setup / installer**, not to the live desktop.

## Phase 3 — Install InterOS app + account setup

1. New **Install InterOS** app (desktop entry + window):
   - Explains the live session and starts the installer.
   - Account creation step moves here / into first-boot GNOME setup (GNOME Initial Setup with InterOS branding).
2. Installer flow: language, keyboard, disk, account (full name, username, password), summary, install.
3. After install: first boot runs GNOME Initial Setup with InterOS branding.

## Phase 4 — GRUB theme (separate repository)

1. New repo `inter-grub`: custom GRUB 2 theme.
   - Background: the InterOS red "INTER" picture (the user's photo).
   - Menu entries at the bottom right.
   - A cycling arrow control to move through entries (arrow icons + Up/Down/Left/Right).
   - Entries:
     - **Start InterOS 1.0.0 Dolomite Developer Preview** (default)
     - **Advanced**
       - InterOS settings modifier (with a warning)
       - Open BIOS/UEFI firmware settings
       - Other OSes on this PC — shown only when other OSes exist
   - Bottom left legend: arrow key icons "Use ↑ ↓ ← → to navigate" + Enter key icon "to select".
   - All Debian wording removed; only "Debian based" in Advanced.
2. Hook the theme into the ISO build (`grub.cfg` `set theme=`, theme files in the ISO).

## Phase 5 — InterMarket (custom app store)

1. New app **InterMarket**:
   - Uses the InterMarket bag logo (user image) on a rounded square.
   - Connects to Flathub (and other Flatpak remotes) through the Flatpak CLI / `libflatpak`.
   - Browse, search, categories, app page with icon, description, screenshots, install / remove / update, progress.
   - Uses the InterOS look (Inter font, red accent, light theme).
2. Add `flatpak` + Flathub remote to the ISO and to the app.
3. More InterOS apps built on the same style as InterMarket (e.g. Inter Files helper, Inter Store, Inter Photos) — listed after InterMarket works.

## Phase 6 — Help app

1. Keep GNOME Help as the base.
2. Add a top page: "This is the official GNOME Help app. Some things are different because InterOS is a little different from GNOME…" with the InterOS notes.
3. Rewrite several articles for InterOS (top bar, dock, pinned files, InterMarket, Install InterOS, website link only here).

## Phase 7 — Build, verify, publish

1. Rebuild the ISO, boot in the VM, check each item with screenshots.
2. Update README / RELEASE_NOTES, `dist/` ISO + `SHA256SUMS`.
3. Push repos: `interos`, `inter-dock`, `inter-grub`, and the InterMarket repo.
4. Publish the new release `v1.0.0-dp1-dolomite` (Developer Preview).

## Order of work

Phase 1 first (it is the visible set of bugs), then Phase 2, 3, 4, 5, 6, one phase per build.
