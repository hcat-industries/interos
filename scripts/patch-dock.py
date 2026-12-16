"""Apply the Inter Dock fork changes to upstream Dash to Dock files."""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / 'inter-dock'


def edit(name, fn):
    path = ROOT / name
    data = path.read_bytes().decode('utf-8')
    new = fn(data)
    if new == data:
        print(f'! no change: {name}')
    else:
        path.write_bytes(new.encode('utf-8'))
        print(f'edited: {name}')


def replace_once(data, old, new, name):
    if old not in data:
        raise SystemExit(f'pattern not found in {name}: {old[:80]!r}')
    if data.count(old) != 1:
        raise SystemExit(f'pattern not unique in {name}: {old[:80]!r}')
    return data.replace(old, new)


# ---- metadata.json ----
def patch_metadata(data):
    data = replace_once(data, '"uuid": "dash-to-dock@micxgx.gmail.com"',
                        '"uuid": "inter-dock@intercomputing.org"', 'metadata.json')
    data = replace_once(data, '"name": "Dash to Dock"',
                        '"name": "Inter Dock"', 'metadata.json')
    data = re.sub(
        r'"description": ".*?",',
        '"description": "The Inter Dock: a fork of Dash to Dock made for InterOS. '
        'It adds pinned files and a workspace icon to the dock.",',
        data, count=1, flags=re.S)
    data = replace_once(data, '"url": "https://ubuntu.github.io/dash-to-dock/"',
                        '"url": "https://inter.hatcat.me"', 'metadata.json')
    return data


# ---- schema ----
def patch_schema(data):
    data = data.replace('org.gnome.shell.extensions.dash-to-dock',
                        'org.gnome.shell.extensions.inter-dock')
    extra = '''    <key type="as" name="pinned-files">
      <default>[]</default>
      <summary>Files pinned to the dock</summary>
      <description>A list of file URIs shown as pinned icons on the dock.</description>
    </key>
    <key type="b" name="show-workspace-icon">
      <default>true</default>
      <summary>Show the workspace icon</summary>
      <description>Show a workspace button on the dock that opens the workspace switcher.</description>
    </key>
  </schema>'''
    return replace_once(data, '  </schema>', extra, 'schema')


# ---- js schema id users ----
def patch_schema_users(data):
    return data.replace('org.gnome.shell.extensions.dash-to-dock',
                        'org.gnome.shell.extensions.inter-dock')


# ---- imports.js ----
def patch_imports(data):
    return replace_once(
        data,
        "export * as FileManager1API from './fileManager1API.js';",
        "export * as FileIcons from './fileIcons.js';\n"
        "export * as FileManager1API from './fileManager1API.js';",
        'imports.js')


# ---- Makefile ----
def patch_makefile(data):
    data = data.replace('UUID = dash-to-dock@micxgx.gmail.com',
                        'UUID = inter-dock@intercomputing.org')
    data = data.replace('INSTALLNAME = dash-to-dock@micxgx.gmail.com',
                        'INSTALLNAME = inter-dock@intercomputing.org')
    data = data.replace('./schemas/org.gnome.shell.extensions.dash-to-dock.gschema.xml',
                        './schemas/org.gnome.shell.extensions.inter-dock.gschema.xml')
    data = data.replace('                fileManager1API.js \\\n',
                        '                fileIcons.js \\\n                fileManager1API.js \\\n')
    return data


# ---- dash.js ----
def patch_dash(data):
    data = replace_once(
        data,
        "import {\r\n    AppIcons,\r\n    Docking,\r\n    Theming,\r\n    Utils,\r\n} from './imports.js';",
        "import {\r\n    AppIcons,\r\n    Docking,\r\n    FileIcons,\r\n    Theming,\r\n    Utils,\r\n} from './imports.js';",
        'dash.js')

    # Create the extras box for pinned files and the workspace icon
    data = replace_once(
        data,
        "        this._box._delegate = this;\r\n        this._boxContainer.add_child(this._box);\r\n",
        "        this._box._delegate = this;\r\n"
        "        this._boxContainer.add_child(this._box);\r\n"
        "\r\n"
        "        // Inter Dock: extra icons (pinned files and the workspace icon)\r\n"
        "        this._extraItems = [];\r\n"
        "        this._workspaceItem = null;\r\n"
        "        this._extrasBox = new St.BoxLayout({\r\n"
        "            name: 'dashtodockExtrasBox',\r\n"
        "            style_class: 'dock-extras-box',\r\n"
        "            x_expand: false,\r\n"
        "            y_expand: false,\r\n"
        "            x_align: Clutter.ActorAlign.CENTER,\r\n"
        "            y_align: this._isHorizontal\r\n"
        "                ? Clutter.ActorAlign.CENTER : Clutter.ActorAlign.START,\r\n"
        "        });\r\n"
        "        this._extrasBox.orientation = this._isHorizontal\r\n"
        "            ? Clutter.Orientation.HORIZONTAL : Clutter.Orientation.VERTICAL;\r\n"
        "        this._boxContainer.add_child(this._extrasBox);\r\n",
        'dash.js')

    # Connect settings changes and icon size changes
    data = replace_once(
        data,
        "        this.connect('destroy', this._onDestroy.bind(this));\r\n",
        "        this.connect('destroy', this._onDestroy.bind(this));\r\n"
        "\r\n"
        "        // Inter Dock: react to pinned file and workspace icon changes\r\n"
        "        this._extraSettings = Docking.DockManager.settings;\r\n"
        "        this._signalsHandler.add([\r\n"
        "            this._extraSettings,\r\n"
        "            'changed::pinned-files',\r\n"
        "            () => this._syncExtras(),\r\n"
        "        ], [\r\n"
        "            this._extraSettings,\r\n"
        "            'changed::show-workspace-icon',\r\n"
        "            () => this._syncExtras(),\r\n"
        "        ]);\r\n"
        "        this.connect('icon-size-changed', () => this._syncExtras());\r\n",
        'dash.js')

    # Helper methods + call in _redisplay
    helpers = '''
    /**
     * Inter Dock: create a container for an extra icon (pinned file or
     * workspace icon) with the same hover label as app icons.
     *
     * @param {Clutter.Actor} button the icon actor
     * @param {string} labelText the label to show on hover
     * @returns {DockDashItemContainer} the container
     */
    _createExtraItem(button, labelText) {
        const item = new DockDashItemContainer(this._position);
        item.setChild(button);

        // The accessible name is set by the item container label.
        button.labelActor = null;
        item.setLabelText(labelText);

        button.connectObject('menu-state-changed', (_icon, opened) => {
            this._itemMenuStateChanged(item, opened);
        }, this);

        this._hookUpLabel(item);

        return item;
    }

    /**
     * Inter Dock: sync the extra icons with the settings.
     */
    _syncExtras() {
        if (!this._extrasBox || !this._extraSettings)
            return;

        const {pinnedFiles = [], showWorkspaceIcon = true} = this._extraSettings;

        // Remove items for files that are no longer pinned.
        const wanted = new Set(pinnedFiles);
        for (let i = this._extraItems.length - 1; i >= 0; i--) {
            const {item, uri} = this._extraItems[i];
            if (!wanted.has(uri)) {
                item.destroy();
                this._extraItems.splice(i, 1);
            }
        }

        // Add items for new pinned files.
        for (const uri of pinnedFiles) {
            if (this._extraItems.some(e => e.uri === uri))
                continue;

            const icon = new FileIcons.DockFileIcon(uri, this._position);
            const item = this._createExtraItem(icon, FileIcons.getFileName(uri));
            this._extrasBox.add_child(item);
            this._extraItems.push({uri, item, icon});
        }

        // Workspace icon.
        if (!this._workspaceItem) {
            const icon = new FileIcons.DockWorkspaceIcon(this._position);
            const item = this._createExtraItem(icon, _('Workspaces'));
            this._extrasBox.add_child(item);
            this._workspaceItem = {item, icon};
        }
        this._workspaceItem.item.visible = showWorkspaceIcon;

        // Keep the order: pinned files first (in settings order), then the
        // workspace icon.
        let index = 0;
        for (const uri of pinnedFiles) {
            const entry = this._extraItems.find(e => e.uri === uri);
            if (entry) {
                this._extrasBox.set_child_at_index(entry.item, index++);
                entry.icon.setIconSize(this.iconSize);
            }
        }
        if (this._workspaceItem) {
            this._extrasBox.set_child_at_index(this._workspaceItem.item, index++);
            this._workspaceItem.icon.setIconSize(this.iconSize);
        }

        this._updateExtrasVisibility();
    }

    _updateExtrasVisibility() {
        if (!this._extrasBox)
            return;

        const hasVisible = this._extraItems.some(e => e.item.visible) ||
            this._workspaceItem?.item.visible;
        this._extrasBox.visible = !!hasVisible;
    }
'''
    data = replace_once(
        data,
        "    vfunc_get_preferred_height(forWidth) {",
        helpers + "\r\n    vfunc_get_preferred_height(forWidth) {",
        'dash.js')

    data = replace_once(
        data,
        "        this._updateNumberOverlay();\r\n\r\n        this.updateShowAppsButton();\r\n",
        "        this._updateNumberOverlay();\r\n\r\n        this._syncExtras();\r\n\r\n        this.updateShowAppsButton();\r\n",
        'dash.js')
    return data


# ---- appIcons.js: show apps menu ----
def patch_appicons(data):
    old = """    _rebuildMenu() {\n        this.removeAll();\n\n        this.addMenuItem(new PopupMenu.PopupSeparatorMenuItem(__('Dash to Dock')));\n\n        const item = this._appendMenuItem(_('Settings'));\n        item.connect('activate', () =>\n            Docking.DockManager.extension.openPreferences());\n    }"""
    new = """    _rebuildMenu() {\n        this.removeAll();\n\n        this.addMenuItem(new PopupMenu.PopupSeparatorMenuItem(__('Inter Dock')));\n\n        const pinFile = this._appendMenuItem(_('Pin File to Dock…'));\n        pinFile.connect('activate', () =>\n            FileIcons.openPinDialog());\n\n        const item = this._appendMenuItem(_('Dock Settings'));\n        item.connect('activate', () =>\n            Docking.DockManager.extension.openPreferences());\n    }"""
    data = replace_once(data, old, new, 'appIcons.js')
    data = replace_once(
        data,
        "import {\n    AppIconIndicators,\n    DBusMenuUtils,\n    Docking,\n    Locations,\n    Theming,\n    Utils,\n    WindowPreview,\n} from './imports.js';",
        "import {\n    AppIconIndicators,\n    DBusMenuUtils,\n    Docking,\n    FileIcons,\n    Locations,\n    Theming,\n    Utils,\n    WindowPreview,\n} from './imports.js';",
        'appIcons.js')
    return data


def patch_scss(data):
    return data + '''

/* Inter Dock: pinned files and workspace icon */
#dashtodockContainer .dock-extras-box {
    spacing: 2px;
}

#dashtodockContainer .dock-extra-button {
    background-color: transparent;
    border-radius: 14px;
    padding: 8px;
    transition-duration: 150ms;
}

#dashtodockContainer .dock-extra-button:hover,
#dashtodockContainer .dock-extra-button:focus {
    background-color: rgba(255, 255, 255, 0.14);
}

#dashtodockContainer .dock-extra-button:active {
    background-color: rgba(255, 255, 255, 0.22);
}
'''


edit('metadata.json', patch_metadata)
edit('schemas/org.gnome.shell.extensions.inter-dock.gschema.xml', patch_schema)
edit('docking.js', patch_schema_users)
edit('prefs.js', patch_schema_users)
edit('imports.js', patch_imports)
edit('Makefile', patch_makefile)
edit('dash.js', patch_dash)
edit('appIcons.js', patch_appicons)
edit('_stylesheet.scss', patch_scss)
print('done')
