#!/usr/bin/env python3
"""InterOS Welcome - first-run guide for InterOS.

Steps: Welcome -> How it works -> Customize the OS -> Done.
Made by Inter Computing (https://inter.hatcat.me).
"""

import os
import subprocess
import sys

import gi

gi.require_version('Gtk', '4.0')
gi.require_version('Adw', '1')
from gi.repository import Adw, Gdk, Gtk  # noqa: E402

APP_ID = 'me.hatcat.InterOS.Welcome'
VERSION = '1.0.0'
PRODUCT = 'InterOS 1.0.0 Dolomite Developer Preview'
DONE_MARKER = os.path.expanduser('~/.config/interos-welcome-done')

LOGO_CANDIDATES = [
    '/usr/share/pixmaps/interos-logo.png',
    '/usr/share/icons/hicolor/256x256/apps/interos-logo.png',
    os.path.join(os.path.dirname(os.path.abspath(__file__)),
                 'data', 'interos-logo.png'),
]

WALLPAPERS = (
    ('InterOS Red', '/usr/share/backgrounds/interos/interos-red.jpg'),
    ('Dolomite', '/usr/share/backgrounds/interos/interos-dolomite.jpg'),
    ('InterOS Light', '/usr/share/backgrounds/interos/interos-light.jpg'),
)

DOCK_POSITIONS = (
    ('Bottom', 'BOTTOM'),
    ('Left', 'LEFT'),
    ('Right', 'RIGHT'),
)

ACCENT_CSS = '''
@define-color accent_bg_color #c8242e;
@define-color accent_color #b81f28;
@define-color accent_fg_color #ffffff;
@define-color window_bg_color #fbf9f7;
@define-color card_bg_color #ffffff;
'''

PAGE_CSS = '''
.inter-logo {
    margin-bottom: 6px;
}
.inter-muted {
    color: alpha(currentColor, 0.62);
    font-size: 13px;
}
.inter-card {
    background-color: @card_bg_color;
    border-radius: 16px;
    padding: 18px;
    box-shadow: 0 1px 3px alpha(black, 0.08);
}
.inter-step-title {
    font-weight: 700;
    font-size: 15px;
}
.inter-hero-title {
    font-size: 30px;
    font-weight: 800;
    color: #c8242e;
}
'''


def find_logo():
    for path in LOGO_CANDIDATES:
        if os.path.isfile(path):
            return path
    return None


def make_logo(size=160):
    path = find_logo()
    if path:
        picture = Gtk.Picture.new_for_filename(path)
        picture.set_content_fit(Gtk.ContentFit.CONTAIN)
        picture.set_size_request(size, size)
        picture.set_halign(Gtk.Align.CENTER)
        picture.add_css_class('inter-logo')
        return picture

    label = Gtk.Label(label='InterOS')
    label.add_css_class('title-1')
    label.add_css_class('inter-logo')
    return label


def make_clamp(child, maximum=520):
    clamp = Adw.Clamp()
    clamp.set_maximum_size(maximum)
    clamp.set_tightening_threshold(340)
    clamp.set_child(child)
    return clamp


def make_status_page(title, description, child=None):
    page = Adw.StatusPage()
    page.set_title(title)
    if description:
        page.set_description(description)
    if child is not None:
        page.set_child(child)
    return page


def gsettings_set(schema, key, value):
    try:
        subprocess.run(['gsettings', 'set', schema, key, value],
                       capture_output=True, text=True, timeout=10)
    except (OSError, subprocess.TimeoutExpired):
        pass


def apply_wallpaper(path):
    uri = f'file://{path}'
    gsettings_set('org.gnome.desktop.background', 'picture-uri', uri)
    gsettings_set('org.gnome.desktop.background', 'picture-uri-dark', uri)


def apply_dock_position(position):
    gsettings_set('org.gnome.shell.extensions.inter-dock',
                  'dock-position', position)


class WelcomeWindow(Adw.ApplicationWindow):
    def __init__(self, app):
        super().__init__(application=app, title='InterOS Welcome')
        self.set_default_size(900, 680)
        self.set_size_request(680, 560)

        self._wallpaper = WALLPAPERS[0][1]
        self._dock_position = DOCK_POSITIONS[0][1]

        self._nav = Adw.NavigationView()
        self.set_content(self._nav)

        self._nav.add(self._build_welcome_page())
        self._nav.add(self._build_how_page())
        self._nav.add(self._build_customize_page())
        self._nav.add(self._build_done_page())

    # ---------------------------------------------------------------- pages
    def _page(self, tag, title, content):
        page = Adw.NavigationPage(child=content, title=title)
        page.set_tag(tag)
        return page

    def _with_header(self, page):
        toolbar = Adw.ToolbarView()
        toolbar.add_top_bar(Adw.HeaderBar())
        toolbar.set_content(page)
        return toolbar

    def _build_welcome_page(self):
        start = Gtk.Button(label='Get Started')
        start.add_css_class('pill')
        start.add_css_class('suggested-action')
        start.set_halign(Gtk.Align.CENTER)
        start.connect('clicked', lambda *_: self._go('how'))

        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        box.set_halign(Gtk.Align.CENTER)
        box.append(make_logo(168))
        box.append(start)

        page = make_status_page(
            'Welcome to InterOS',
            f'{PRODUCT}\nA calm, open operating system by Inter Computing.',
            box)
        return self._page('welcome', 'Welcome', self._with_header(page))

    def _build_how_page(self):
        steps = [
            ('Powered by Debian',
             'InterOS is built on Debian 13 (trixie) with the GNOME 48 '
             'desktop. Debian gives InterOS a stable base and thousands of '
             'free apps.'),
            ('Inter Dock',
             'The dock at the bottom of the screen shows your apps. Click '
             'Show Apps to see all apps, and right-click an app to pin it. '
             'You can also pin a file to the dock: it opens with one click.'),
            ('Inter Identity Bar',
             'The top bar shows the Inter X icon on the left, the name of '
             'the open app, the clock and the system status. Click the '
             'Inter X icon to open Activities. Right-click it for the menu: '
             'About InterOS, Files, Settings or Power Off.'),
            ('InterMarket',
             'InterMarket is the InterOS app store. It connects to Flathub '
             'so you can find, install and update apps.'),
            ('Install InterOS',
             'You can try InterOS from the live session, or open Install '
             'InterOS from the dock to put it on your PC. The installer asks '
             'for your language, keyboard, disk and account, then installs '
             'InterOS for you.'),
        ]

        listbox = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        for title, text in steps:
            card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
            card.add_css_class('inter-card')
            heading = Gtk.Label(label=title, xalign=0)
            heading.add_css_class('inter-step-title')
            card.append(heading)
            body = Gtk.Label(label=text, xalign=0, wrap=True)
            body.add_css_class('inter-muted')
            card.append(body)
            listbox.append(card)

        heading = Gtk.Label(label='How it works', xalign=0)
        heading.add_css_class('inter-hero-title')
        sub = Gtk.Label(
            label='A short guide to InterOS. It is powered by Debian.',
            xalign=0, wrap=True)
        sub.add_css_class('inter-muted')

        nxt = Gtk.Button(label='Continue')
        nxt.add_css_class('pill')
        nxt.add_css_class('suggested-action')
        nxt.set_halign(Gtk.Align.CENTER)
        nxt.connect('clicked', lambda *_: self._go('customize'))

        content = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        content.set_margin_top(18)
        content.set_margin_bottom(24)
        content.set_margin_start(24)
        content.set_margin_end(24)
        content.append(heading)
        content.append(sub)
        content.append(listbox)
        content.append(nxt)

        scrolled = Gtk.ScrolledWindow()
        scrolled.set_vexpand(True)
        scrolled.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        scrolled.set_child(make_clamp(content, 560))
        return self._page('how', 'How it works', self._with_header(scrolled))

    def _build_customize_page(self):
        content = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=16)
        content.set_margin_top(18)
        content.set_margin_bottom(24)
        content.set_margin_start(24)
        content.set_margin_end(24)

        heading = Gtk.Label(label='Customize the OS', xalign=0)
        heading.add_css_class('inter-hero-title')
        sub = Gtk.Label(
            label='Pick a wallpaper and where the dock sits. '
                  'You can change both later in Settings.',
            xalign=0, wrap=True)
        sub.add_css_class('inter-muted')
        content.append(heading)
        content.append(sub)

        # Wallpaper choices.
        wp_card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        wp_card.add_css_class('inter-card')
        wp_title = Gtk.Label(label='Wallpaper', xalign=0)
        wp_title.add_css_class('inter-step-title')
        wp_card.append(wp_title)
        wp_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        wp_group = None
        self._wp_buttons = []
        for label, path in WALLPAPERS:
            btn = Gtk.CheckButton(label=label)
            if wp_group is None:
                wp_group = btn
            else:
                btn.set_group(wp_group)
            btn.set_active(path == self._wallpaper)
            btn.connect('toggled', self._on_wallpaper, path)
            wp_box.append(btn)
            self._wp_buttons.append(btn)
        wp_card.append(wp_box)
        content.append(wp_card)

        # Dock position choices.
        dock_card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        dock_card.add_css_class('inter-card')
        dock_title = Gtk.Label(label='Dock position', xalign=0)
        dock_title.add_css_class('inter-step-title')
        dock_card.append(dock_title)
        dock_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        dock_group = None
        for label, value in DOCK_POSITIONS:
            btn = Gtk.CheckButton(label=label)
            if dock_group is None:
                dock_group = btn
            else:
                btn.set_group(dock_group)
            btn.set_active(value == self._dock_position)
            btn.connect('toggled', self._on_dock, value)
            dock_box.append(btn)
        dock_card.append(dock_box)
        content.append(dock_card)

        nxt = Gtk.Button(label='Done')
        nxt.add_css_class('pill')
        nxt.add_css_class('suggested-action')
        nxt.set_halign(Gtk.Align.CENTER)
        nxt.connect('clicked', lambda *_: self._go('done'))
        content.append(nxt)

        scrolled = Gtk.ScrolledWindow()
        scrolled.set_vexpand(True)
        scrolled.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        scrolled.set_child(make_clamp(content, 560))
        return self._page('customize', 'Customize the OS',
                          self._with_header(scrolled))

    def _build_done_page(self):
        self._done_summary = Gtk.Label(label='')
        self._done_summary.set_wrap(True)
        self._done_summary.set_justify(Gtk.Justification.CENTER)
        self._done_summary.add_css_class('inter-muted')

        finish = Gtk.Button(label='Start Using InterOS')
        finish.add_css_class('pill')
        finish.add_css_class('suggested-action')
        finish.set_halign(Gtk.Align.CENTER)
        finish.connect('clicked', self._on_finish)

        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        box.set_halign(Gtk.Align.CENTER)
        box.append(make_logo(120))
        box.append(self._done_summary)

        page = make_status_page(
            'You are all set',
            'Welcome to InterOS, by Inter Computing.',
            box)

        actions = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        actions.set_halign(Gtk.Align.CENTER)
        actions.append(finish)

        scrolled = Gtk.ScrolledWindow()
        scrolled.set_vexpand(True)
        scrolled.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        holder = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        holder.append(page)
        holder.append(actions)
        scrolled.set_child(holder)
        return self._page('done', 'Done', self._with_header(scrolled))

    # ----------------------------------------------------------- customize
    def _on_wallpaper(self, button, path):
        if not button.get_active():
            return
        self._wallpaper = path
        apply_wallpaper(path)

    def _on_dock(self, button, position):
        if not button.get_active():
            return
        self._dock_position = position
        apply_dock_position(position)

    # ---------------------------------------------------------------- done
    def _prepare_done(self):
        wallpaper = self._wallpaper.rsplit('/', 1)[-1]
        self._done_summary.set_label(
            f'{PRODUCT}\n\nWallpaper: {wallpaper}\n'
            f'Dock: {self._dock_position.lower()}\n\n'
            'You can change both later in Settings. Open Install InterOS '
            'from the dock to put InterOS on your PC.')

    def _on_finish(self, *_args):
        try:
            os.makedirs(os.path.dirname(DONE_MARKER), exist_ok=True)
            with open(DONE_MARKER, 'w', encoding='utf-8') as marker:
                marker.write(f'{PRODUCT}\n')
        except OSError:
            pass
        self.get_application().quit()

    def _go(self, tag):
        if tag == 'done':
            self._prepare_done()
        self._nav.push_by_tag(tag)


class WelcomeApp(Adw.Application):
    def __init__(self):
        super().__init__(application_id=APP_ID)
        self.window = None

    def do_startup(self):
        Adw.Application.do_startup(self)
        Adw.StyleManager.get_default().set_color_scheme(
            Adw.ColorScheme.FORCE_LIGHT)

        display = Gdk.Display.get_default()
        if display is not None:
            for css in (ACCENT_CSS, PAGE_CSS):
                provider = Gtk.CssProvider()
                provider.load_from_string(css)
                Gtk.StyleContext.add_provider_for_display(
                    display, provider,
                    Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)

    def do_activate(self):
        if self.window is None:
            self.window = WelcomeWindow(self)
        self.window.present()


def main():
    if os.path.isfile(DONE_MARKER):
        return 0
    app = WelcomeApp()
    return app.run(sys.argv)


if __name__ == '__main__':
    sys.exit(main())
