// -*- mode: js; js-indent-level: 4; indent-tabs-mode: nil -*-
//
// Inter Dock: pinned file icons and workspace icon.
// Part of the Inter Dock fork of Dash to Dock (GPL-2.0).

import {
    Clutter,
    Gio,
    GLib,
    GObject,
    St,
} from './dependencies/gi.js';

import {
    Main,
    PopupMenu,
} from './dependencies/shell/ui.js';

import {
    Docking,
    Utils,
} from './imports.js';

import {Extension} from './dependencies/shell/extensions/extension.js';

const {gettext: __} = Extension;

const PIN_HELPER = 'inter-dock-pin';

/**
 * Return a display name for a file URI.
 *
 * @param {string} uri a file URI
 * @returns {string} the file name
 */
export function getFileName(uri) {
    try {
        const file = Gio.File.new_for_uri(uri);
        const name = file.get_basename();
        if (name)
            return name;
    } catch {
        // Fall through to the generic name.
    }
    return __('File');
}

/**
 * Add a right-click popup menu to an actor.
 *
 * @param {Clutter.Actor} actor the actor
 * @param {Function} callback called to open the menu
 */
function setupPopupGestures(actor, callback) {
    if (actor.connect)
        actor.connect('popup-menu', callback);

    if (!Clutter.LongPressGesture || !Clutter.ClickGesture)
        return;

    const longPressGesture = new Clutter.LongPressGesture();
    longPressGesture.connect('recognize', callback);
    actor.add_action(longPressGesture);

    const rightClickGesture = new Clutter.ClickGesture({
        required_button: Clutter.BUTTON_SECONDARY,
        recognize_on_press: true,
    });
    rightClickGesture.connect('recognize', callback);
    actor.add_action(rightClickGesture);
}

/**
 * Base class for the extra dock icons (pinned files, workspace icon).
 */
const DockExtraIcon = GObject.registerClass({
    GTypeFlags: GObject.TypeFlags.ABSTRACT,
    Signals: {
        'menu-state-changed': {param_types: [GObject.TYPE_BOOLEAN]},
        'sync-tooltip': {},
    },
}, class DockExtraIcon extends St.Button {
    _init(position, styleClass) {
        super._init({
            style_class: `dock-extra-button ${styleClass}`,
            can_focus: true,
            track_hover: true,
            reactive: true,
        });

        this._position = position;
        this.icon = new St.Icon({
            style_class: 'dock-extra-icon',
            icon_size: 48,
        });
        this.set_child(this.icon);

        this._menu = null;
        this._menuManager = new PopupMenu.PopupMenuManager(this);

        setupPopupGestures(this, () => this.popupMenu());
        this.connect('clicked', () => this._onActivated());
    }

    setIconSize(size) {
        this.icon.icon_size = size;
    }

    _onActivated() {
    }

    _buildMenu() {
        return null;
    }

    popupMenu() {
        this.fake_release();

        if (!this._menu) {
            const menu = this._buildMenu();
            if (!menu)
                return false;

            this._menu = menu;
            this._menu.connect('open-state-changed', (_menu, opened) => {
                this.emit('menu-state-changed', opened);
                if (!opened)
                    this.set_hover(false);
            });
            this._menuManager.addMenu(this._menu);
            this._menuManager.ignoreRelease?.();
        }

        this.set_hover(true);
        this.emit('menu-state-changed', true);
        this._menu.popup();
        return false;
    }

    destroy() {
        this._menu?.destroy();
        this._menu = null;
        super.destroy();
    }
});

/**
 * A simple menu used by the extra dock icons.
 */
class DockExtraMenu extends PopupMenu.PopupMenu {
    constructor(source) {
        super(source, 0.5, Utils.getPosition());

        this._signalsHandler = new Utils.GlobalSignalsHandler(this);
        this.blockSourceEvents = true;

        this.actor.add_style_class_name('app-menu');
        this.actor.add_style_class_name('dock-app-menu');

        this._signalsHandler.add(source, 'notify::mapped', () => {
            if (!source.mapped)
                this.close();
        });
        this._signalsHandler.add(source, 'destroy', () => this.destroy());

        Main.uiGroup.add_child(this.actor);
    }

    _appendMenuItem(labelText) {
        const item = new PopupMenu.PopupMenuItem(labelText);
        this.addMenuItem(item);
        return item;
    }

    destroy() {
        super.destroy();
        delete this._signalsHandler;
    }
}

/**
 * A pinned file on the dock.
 */
export const DockFileIcon = GObject.registerClass(
class DockFileIcon extends DockExtraIcon {
    _init(uri, position) {
        super._init(position, 'dock-file-icon');

        this.uri = uri;
        this.file = Gio.File.new_for_uri(uri);
        this._menuManager = new PopupMenu.PopupMenuManager(this);
        this.accessible_name = getFileName(uri);

        this._updateIcon();
    }

    _updateIcon() {
        let gicon = null;
        try {
            const info = this.file.query_info(
                'standard::icon',
                Gio.FileQueryInfoFlags.NONE,
                null);
            gicon = info.get_icon();
        } catch {
            gicon = null;
        }

        if (gicon)
            this.icon.gicon = gicon;
        else
            this.icon.icon_name = 'text-x-generic';
    }

    _onActivated() {
        this._open();
    }

    _open() {
        try {
            if (!this.file.query_exists(null)) {
                Main.notify(__('File not found'), getFileName(this.uri));
                return;
            }
            Gio.AppInfo.launch_default_for_uri(
                this.uri, global.create_app_launch_context(0, -1));
        } catch (e) {
            Main.notifyError(__('Could not open file'), e.message);
        }
    }

    _showInFiles() {
        Gio.DBus.session.call(
            'org.freedesktop.FileManager1',
            '/org/freedesktop/FileManager1',
            'org.freedesktop.FileManager1',
            'ShowItems',
            new GLib.Variant('(ass)', [[this.uri], '']),
            null,
            Gio.DBusCallFlags.NONE,
            -1,
            null,
            null);
    }

    _unpin() {
        const settings = Docking.DockManager.settings;
        const pinned = [...(settings.pinnedFiles ?? [])];
        const index = pinned.indexOf(this.uri);
        if (index === -1)
            return;

        pinned.splice(index, 1);
        settings.set_strv('pinned-files', pinned);
    }

    _buildMenu() {
        const menu = new DockExtraMenu(this);

        const openItem = menu._appendMenuItem(__('Open'));
        openItem.connect('activate', () => this._open());

        const revealItem = menu._appendMenuItem(__('Show in Files'));
        revealItem.connect('activate', () => this._showInFiles());

        menu.addMenuItem(new PopupMenu.PopupSeparatorMenuItem());

        const unpinItem = menu._appendMenuItem(__('Unpin from Dock'));
        unpinItem.connect('activate', () => this._unpin());

        return menu;
    }
});

/**
 * Workspace icon: opens the workspace switcher and lets the user
 * switch between workspaces.
 */
export const DockWorkspaceIcon = GObject.registerClass(
class DockWorkspaceIcon extends DockExtraIcon {
    _init(position) {
        super._init(position, 'dock-workspace-icon');

        this.icon.icon_name = 'inter-workspace-symbolic';
        this.icon.fallback_icon_name = 'view-paged-symbolic';
        this.accessible_name = __('Workspaces');
    }

    _onActivated() {
        this._toggleOverview();
    }

    _toggleOverview() {
        if (Main.overview.visible)
            Main.overview.hide();
        else
            Main.overview.show();
    }

    _activateWorkspace(index) {
        const workspace = global.workspace_manager.get_workspace_by_index(index);
        if (!workspace)
            return;

        if (Main.overview.visible)
            Main.overview.hide();

        workspace.activate(global.get_current_time());
    }

    _buildMenu() {
        const menu = new DockExtraMenu(this);

        const showItem = menu._appendMenuItem(__('Show Workspaces'));
        showItem.connect('activate', () => Main.overview.show());

        menu.addMenuItem(new PopupMenu.PopupSeparatorMenuItem(__('Workspaces')));

        const workspaceManager = global.workspace_manager;
        const activeIndex = workspaceManager.get_active_workspace_index();
        const nWorkspaces = workspaceManager.get_n_workspaces();

        for (let i = 0; i < nWorkspaces; i++) {
            const item = menu._appendMenuItem(__('Workspace %d').format(i + 1));
            if (i === activeIndex)
                item.setOrnament(PopupMenu.Ornament.DOT);
            item.connect('activate', () => this._activateWorkspace(i));
        }

        return menu;
    }
});

/**
 * Find the pin helper and add a file to the dock by asking the user.
 */
export function openPinDialog() {
    const program = GLib.find_program_in_path(PIN_HELPER) ?? `/${PIN_HELPER}`;
    try {
        Gio.Subprocess.new([program, '--choose'], Gio.SubprocessFlags.NONE);
    } catch (e) {
        Main.notifyError(__('Could not open the file dialog'), e.message);
    }
}
