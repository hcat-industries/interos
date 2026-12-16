from pathlib import Path

p = Path('inter-dock/README.md')
d = p.read_bytes().decode().replace('\r\n', '\n')
if d.startswith('# Inter Dock'):
    print('already updated')
    raise SystemExit(0)

header = '''# Inter Dock

**Inter Dock** is the dock of **InterOS** - a fork of [Dash to Dock](https://github.com/micheleg/dash-to-dock)
by Michele Gaio and contributors (GPL-2.0), made by **Inter Computing** (<https://inter.hatcat.me>).
It runs on GNOME Shell 48 (Debian 13) and is preinstalled and enabled by default in InterOS.

## What this fork adds

### 1. File pinning to the dock

Pin files (documents, images, PDFs, ...) to the dock:

- Click the **Show Apps** button at the end of the dock, then **Pin File to Dock...**
  and choose a file in the dialog.
- Or from a terminal: `inter-dock-pin ~/Documents/file.pdf`
  (`inter-dock-pin --list`, `inter-dock-pin --remove FILE`).

Pinned files appear as icons on the dock next to the workspace icon:

- **Left click** opens the file with the default application.
- **Right click** shows *Open*, *Show in Files* and *Unpin from Dock*.

Pinned files are stored in the `pinned-files` GSettings key (list of file URIs).

Files added by this fork:

- `fileIcons.js` - `DockFileIcon`, `DockWorkspaceIcon`, their menus and the pin dialog launcher.
- `helpers/inter-dock-pin` - Python helper that pins, unpins and lists files, and opens the GTK4 file dialog.
- `dash.js` - extra icons box (`_createExtraItem`, `_syncExtras`) next to the app icons.
- `appIcons.js` - the Show Apps menu now has *Pin File to Dock...* and *Dock Settings*.
- Schema keys: `pinned-files` (`as`) and `show-workspace-icon` (`b`).

### 2. Workspace icon

The workspace icon (`inter-workspace-symbolic`) sits at the end of the dock:

- **Left click** toggles the overview / workspace switcher.
- **Right click** shows *Show Workspaces* and the list of workspaces; click a workspace to go to it.
- Disable it with the `show-workspace-icon` GSettings key.

### Fork changes

- UUID: `inter-dock@intercomputing.org`, name: **Inter Dock**, schema id: `org.gnome.shell.extensions.inter-dock`.
- Stylesheet compiled to `stylesheet.css` (new rules for `.dock-extras-box` and `.dock-extra-button`).

### Build and install

```bash
make                      # builds schemas, stylesheet and translations
make install              # system install (run as root: DESTDIR= make install)
cp helpers/inter-dock-pin /usr/bin/
cp schemas/org.gnome.shell.extensions.inter-dock.gschema.xml /usr/share/glib-2.0/schemas/
glib-compile-schemas /usr/share/glib-2.0/schemas
```

Then enable `inter-dock@intercomputing.org` (in InterOS it is enabled by default).

---

The original Dash to Dock README follows.

'''
p.write_bytes((header + d).encode())
print('README updated')
