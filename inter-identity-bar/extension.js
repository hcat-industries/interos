// Inter Identity Bar - the InterOS top bar extension.
// Part of InterOS, made by Inter Computing (https://inter.hatcat.me).

import Clutter from 'gi://Clutter';
import Gio from 'gi://Gio';
import GLib from 'gi://GLib';
import GObject from 'gi://GObject';
import Shell from 'gi://Shell';
import St from 'gi://St';

import * as Main from 'resource:///org/gnome/shell/ui/main.js';
import * as PanelMenu from 'resource:///org/gnome/shell/ui/panelMenu.js';
import * as PopupMenu from 'resource:///org/gnome/shell/ui/popupMenu.js';
import {Extension} from 'resource:///org/gnome/shell/extensions/extension.js';

const PRODUCT_NAME = 'InterOS 1.0.0 Dolomite Developer Preview';
const MAX_APP_NAME_LENGTH = 24;
const APP_NAME_OVERRIDES = {
    'me.hatcat.InterOS.Welcome': 'InterOS Welcome',
    'me.hatcat.InterOS.Welcome.desktop': 'InterOS Welcome',
    'interos-install.desktop': 'Install InterOS',
};

function spawn(argv) {
    try {
        Gio.Subprocess.new(argv, Gio.SubprocessFlags.NONE);
    } catch (e) {
        logError(e, `Inter Identity Bar: cannot run ${argv.join(' ')}`);
    }
}

// The top-left button behaves like the GNOME Activities button: a left click
// opens and closes the Activities overview. A right click opens the Inter menu.
const InterIdentityButton = GObject.registerClass(
class InterIdentityButton extends PanelMenu.Button {
    _init() {
        super._init(0.0, 'Activities', false);
    }

    vfunc_event(event) {
        const type = event.type();

        if (type === Clutter.EventType.BUTTON_PRESS) {
            const button = event.get_button();
            if (button === Clutter.BUTTON_SECONDARY ||
                button === Clutter.BUTTON_MIDDLE) {
                this.menu.toggle();
            } else {
                if (this.menu.isOpen)
                    this.menu.close();
                Main.overview.toggle();
            }
            return Clutter.EVENT_STOP;
        }

        if (type === Clutter.EventType.TOUCH_BEGIN) {
            if (this.menu.isOpen)
                this.menu.close();
            Main.overview.toggle();
            return Clutter.EVENT_STOP;
        }

        return Clutter.EVENT_PROPAGATE;
    }
});

export default class InterIdentityBarExtension extends Extension {
    enable() {
        this._themeContext = St.ThemeContext.get_for_stage(global.stage);
        this._theme = this._themeContext.get_theme();
        this._stylesheet = Gio.File.new_for_path(
            GLib.build_filenamev([this.dir.get_path(), 'stylesheet.css']));
        try {
            this._theme.load_stylesheet(this._stylesheet);
        } catch (e) {
            logError(e, 'Inter Identity Bar: cannot load stylesheet');
        }

        Main.panel.add_style_class_name('inter-identity-bar');

        // Hide the default "Activities" button. The Inter button replaces it.
        this._activities = Main.panel.statusArea.activities ?? null;
        this._activities?.container?.hide();

        this._button = new InterIdentityButton();
        this._button.add_style_class_name('inter-identity-button');

        const box = new St.BoxLayout({
            style_class: 'inter-identity-box',
            x_expand: false,
            y_expand: false,
            y_align: Clutter.ActorAlign.CENTER,
        });

        const logoPath = GLib.build_filenamev([
            this.dir.get_path(), 'icons', 'inter-x.png',
        ]);
        const logo = new St.Icon({
            gicon: new Gio.FileIcon({file: Gio.File.new_for_path(logoPath)}),
            style_class: 'inter-identity-logo',
            icon_size: 18,
            y_align: Clutter.ActorAlign.CENTER,
        });
        box.add_child(logo);

        this._appLabel = new St.Label({
            text: 'Activities',
            style_class: 'inter-identity-app-label',
            y_align: Clutter.ActorAlign.CENTER,
        });
        box.add_child(this._appLabel);

        this._button.add_child(box);
        Main.panel.addToStatusArea('inter-identity-menu', this._button, 0, 'left');

        this._buildMenu();
        this._syncAppLabel();

        this._tracker = Shell.WindowTracker.get_default();
        this._tracker.connectObject('notify::focus-app',
            () => this._syncAppLabel(), this);
        this._button.connectObject('destroy', () => {
            this._tracker?.disconnectObject(this);
        }, this);
        Main.overview.connectObject('showing', () => this._syncAppLabel(), this);
        Main.overview.connectObject('hiding', () => this._syncAppLabel(), this);
    }

    disable() {
        Main.overview.disconnectObject(this);
        this._tracker?.disconnectObject(this);
        this._tracker = null;

        this._button?.destroy();
        this._button = null;
        this._appLabel = null;

        if (this._activities?.container)
            this._activities.container.show();
        this._activities = null;

        Main.panel.remove_style_class_name('inter-identity-bar');

        if (this._theme && this._stylesheet) {
            try {
                this._theme.unload_stylesheet(this._stylesheet);
            } catch (e) {
                logError(e, 'Inter Identity Bar: cannot unload stylesheet');
            }
        }
        this._theme = null;
        this._themeContext = null;
        this._stylesheet = null;
    }

    _buildMenu() {
        const menu = this._button.menu;

        // Header with the InterOS logo, name and version.
        const headerSection = new PopupMenu.PopupMenuSection();
        const header = new St.BoxLayout({
            style_class: 'inter-identity-menu-header',
            orientation: Clutter.Orientation.VERTICAL,
            x_expand: true,
        });

        const headerLogoPath = GLib.build_filenamev([
            this.dir.get_path(), 'icons', 'inter-mark-white.png',
        ]);
        const headerLogo = new St.Icon({
            gicon: new Gio.FileIcon({
                file: Gio.File.new_for_path(headerLogoPath),
            }),
            style_class: 'inter-identity-menu-logo',
            icon_size: 40,
        });
        header.add_child(headerLogo);

        header.add_child(new St.Label({
            text: 'InterOS',
            style_class: 'inter-identity-menu-title',
        }));
        header.add_child(new St.Label({
            text: '1.0.0 Dolomite Developer Preview',
            style_class: 'inter-identity-menu-subtitle',
        }));
        header.add_child(new St.Label({
            text: 'by Inter Computing',
            style_class: 'inter-identity-menu-subtitle',
        }));

        headerSection.actor.add_child(header);
        menu.addMenuItem(headerSection);

        menu.addMenuItem(new PopupMenu.PopupSeparatorMenuItem());

        this._addItem('About InterOS', () => spawn(['gnome-control-center', 'system']));
        this._addItem('Files', () => spawn(['nautilus', '--new-window']));
        this._addItem('Settings', () => spawn(['gnome-control-center']));

        menu.addMenuItem(new PopupMenu.PopupSeparatorMenuItem());

        this._addItem('Power Off…', () => spawn(['gnome-session-quit', '--power-off']));
    }

    _addItem(label, callback) {
        const item = new PopupMenu.PopupMenuItem(label);
        item.connect('activate', () => {
            this._button.menu.close();
            callback();
        });
        this._button.menu.addMenuItem(item);
        return item;
    }

    _syncAppLabel() {
        if (!this._appLabel)
            return;

        let text = 'Activities';
        const app = this._tracker?.focus_app;
        if (app && !Main.overview.visible) {
            const id = app.get_id?.() ?? '';
            text = APP_NAME_OVERRIDES[id] ?? app.get_name();
            if (text.startsWith('me.hatcat.InterOS.Welcome'))
                text = 'InterOS Welcome';
            if (text.length > MAX_APP_NAME_LENGTH)
                text = `${text.slice(0, MAX_APP_NAME_LENGTH - 1)}…`;
        }
        this._appLabel.set_text(text);
        this._button.set_accessible_name(text);
    }
}

export {PRODUCT_NAME};
