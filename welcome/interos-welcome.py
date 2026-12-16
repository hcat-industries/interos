#!/usr/bin/env python3
"""InterOS Welcome - first-run setup for InterOS.

Steps: Welcome -> Create account -> Connect GitHub -> Done.
Made by Inter Computing (https://inter.hatcat.me).
"""

import os
import re
import shutil
import subprocess
import sys
import threading

import gi

gi.require_version('Gtk', '4.0')
gi.require_version('Adw', '1')
from gi.repository import Adw, Gdk, Gio, GLib, Gtk  # noqa: E402

APP_ID = 'me.hatcat.InterOS.Welcome'
VERSION = '1.0.0'
PRODUCT = 'InterOS Development Beta 1.0.0 Dolomite'
WEBSITE = 'https://inter.hatcat.me'
CREATE_USER_HELPER = '/usr/libexec/interos-welcome/create-user'
DONE_MARKER = os.path.expanduser('~/.config/interos-welcome-done')

USERNAME_RE = re.compile(r'^[a-z_][a-z0-9_-]{0,31}$')
LOGO_CANDIDATES = [
    '/usr/share/pixmaps/interos-logo.png',
    '/usr/share/icons/hicolor/512x512/apps/interos-logo.png',
    os.path.join(os.path.dirname(os.path.abspath(__file__)),
                 'data', 'interos-logo.png'),
]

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
.inter-error {
    color: #b3261e;
    font-size: 13px;
}
.inter-code {
    font-family: monospace;
    font-size: 30px;
    font-weight: 700;
    letter-spacing: 4px;
    color: #c8242e;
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

    label = Gtk.Label(label='INTER OS')
    label.add_css_class('title-1')
    label.add_css_class('inter-logo')
    return label


def make_clamp(child, maximum=420):
    clamp = Adw.Clamp()
    clamp.set_maximum_size(maximum)
    clamp.set_tightening_threshold(320)
    clamp.set_child(child)
    return clamp


def make_status_page(title, description, child=None, icon_name=None):
    page = Adw.StatusPage()
    page.set_title(title)
    if description:
        page.set_description(description)
    if icon_name:
        page.set_icon_name(icon_name)
    if child is not None:
        page.set_child(child)
    return page


class WelcomeWindow(Adw.ApplicationWindow):
    def __init__(self, app):
        super().__init__(application=app, title='InterOS Welcome')
        self.set_default_size(900, 680)
        self.set_size_request(680, 560)

        self._created_user = None
        self._github_login = None
        self._gh_process = None
        self._gh_cancel = False

        self._nav = Adw.NavigationView()
        self.set_content(self._nav)

        self._nav.add(self._build_welcome_page())
        self._nav.add(self._build_account_page())
        self._nav.add(self._build_github_page())
        self._nav.add(self._build_done_page())

    # ---------------------------------------------------------------- pages
    def _page(self, tag, title, content):
        page = Adw.NavigationPage(child=content, title=title)
        page.set_tag(tag)
        return page

    def _build_welcome_page(self):
        start = Gtk.Button(label='Get Started')
        start.add_css_class('pill')
        start.add_css_class('suggested-action')
        start.set_halign(Gtk.Align.CENTER)
        start.connect('clicked', lambda *_: self._go('account'))

        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        box.set_halign(Gtk.Align.CENTER)
        box.append(make_logo(168))

        website = Gtk.LinkButton(uri=WEBSITE, label='inter.hatcat.me')
        website.set_halign(Gtk.Align.CENTER)
        box.append(website)
        box.append(start)

        page = make_status_page(
            'Welcome to InterOS',
            'Development Beta 1.0.0 · Dolomite\nA calm, open operating system by Inter Computing.',
            box)

        toolbar = Adw.ToolbarView()
        toolbar.add_top_bar(Adw.HeaderBar())
        toolbar.set_content(page)
        return self._page('welcome', 'Welcome', toolbar)

    def _build_account_page(self):
        group = Adw.PreferencesGroup()
        group.set_title('Create your account')
        group.set_description('Use this account to sign in to InterOS.')

        self._fullname_row = Adw.EntryRow(title='Full name')
        self._fullname_row.set_show_apply_button(False)
        group.add(self._fullname_row)

        self._username_row = Adw.EntryRow(title='Username')
        self._username_row.set_show_apply_button(False)
        group.add(self._username_row)

        self._password_row = Adw.PasswordEntryRow(title='Password')
        group.add(self._password_row)

        self._confirm_row = Adw.PasswordEntryRow(title='Confirm password')
        group.add(self._confirm_row)

        for row in (self._fullname_row, self._username_row,
                    self._password_row, self._confirm_row):
            row.connect('changed', self._on_account_changed)

        self._account_banner = Adw.Banner(revealed=False)
        self._account_banner.set_title('')

        create = Gtk.Button(label='Create Account')
        create.add_css_class('pill')
        create.add_css_class('suggested-action')
        create.set_halign(Gtk.Align.CENTER)
        self._create_button = create
        create.connect('clicked', self._on_create_account)

        skip = Gtk.Button(label='Skip for now')
        skip.add_css_class('flat')
        skip.set_halign(Gtk.Align.CENTER)
        skip.connect('clicked', lambda *_: self._go('github'))

        hint = Gtk.Label(
            label='Your account works offline. You can also use it on the '
                  'installed system.')
        hint.add_css_class('inter-muted')
        hint.set_wrap(True)
        hint.set_justify(Gtk.Justification.CENTER)

        content = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=16)
        content.set_margin_top(24)
        content.set_margin_bottom(24)
        content.set_margin_start(24)
        content.set_margin_end(24)
        content.append(self._account_banner)
        content.append(group)
        content.append(create)
        content.append(skip)
        content.append(hint)

        scrolled = Gtk.ScrolledWindow()
        scrolled.set_vexpand(True)
        scrolled.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        scrolled.set_child(make_clamp(content, 520))

        toolbar = Adw.ToolbarView()
        toolbar.add_top_bar(Adw.HeaderBar())
        toolbar.set_content(scrolled)
        self._on_account_changed()
        return self._page('account', 'Create account', toolbar)

    def _build_github_page(self):
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)
        box.set_margin_top(8)
        box.set_margin_bottom(8)

        icon = Gtk.Image.new_from_icon_name('web-browser-symbolic')
        icon.set_pixel_size(48)
        icon.set_halign(Gtk.Align.CENTER)
        box.append(icon)

        title = Gtk.Label(label='Connect GitHub')
        title.add_css_class('title-1')
        title.set_halign(Gtk.Align.CENTER)
        box.append(title)

        desc = Gtk.Label(
            label='Connect your GitHub account to publish and share projects '
                  'with Inter Computing. You can skip this step and connect '
                  'later.')
        desc.set_wrap(True)
        desc.set_justify(Gtk.Justification.CENTER)
        box.append(desc)

        card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        card.add_css_class('inter-card')
        self._github_status = Gtk.Label(label='Not connected')
        self._github_status.add_css_class('title-3')
        self._github_status.set_wrap(True)
        card.append(self._github_status)
        box.append(card)

        self._github_code_label = Gtk.Label(label='')
        self._github_code_label.add_css_class('inter-code')
        self._github_code_label.set_halign(Gtk.Align.CENTER)
        self._github_code_label.set_visible(False)
        self._github_code_label.set_selectable(True)
        box.append(self._github_code_label)

        self._github_hint = Gtk.Label(label='')
        self._github_hint.add_css_class('inter-muted')
        self._github_hint.set_wrap(True)
        self._github_hint.set_justify(Gtk.Justification.CENTER)
        self._github_hint.set_visible(False)
        box.append(self._github_hint)

        self._github_banner = Adw.Banner(revealed=False)

        connect = Gtk.Button(label='Connect with GitHub')
        connect.add_css_class('pill')
        connect.add_css_class('suggested-action')
        connect.set_halign(Gtk.Align.CENTER)
        connect.connect('clicked', self._on_connect_github)
        self._connect_button = connect
        box.append(connect)

        skip = Gtk.Button(label='Skip for now')
        skip.add_css_class('flat')
        skip.set_halign(Gtk.Align.CENTER)
        skip.connect('clicked', lambda *_: self._go('done'))
        box.append(skip)

        note = Gtk.Label(
            label='InterOS uses the GitHub CLI (gh). A browser window opens '
                  'to finish the connection.')
        note.add_css_class('inter-muted')
        note.set_wrap(True)
        note.set_justify(Gtk.Justification.CENTER)
        box.append(note)

        content = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        content.set_margin_top(24)
        content.set_margin_bottom(24)
        content.set_margin_start(24)
        content.set_margin_end(24)
        content.append(self._github_banner)
        content.append(box)

        scrolled = Gtk.ScrolledWindow()
        scrolled.set_vexpand(True)
        scrolled.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        scrolled.set_child(make_clamp(content, 520))

        toolbar = Adw.ToolbarView()
        toolbar.add_top_bar(Adw.HeaderBar())
        toolbar.set_content(scrolled)
        return self._page('github', 'Connect GitHub', toolbar)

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

        website = Gtk.LinkButton(uri=WEBSITE, label='inter.hatcat.me')
        website.set_halign(Gtk.Align.CENTER)

        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        box.set_halign(Gtk.Align.CENTER)
        box.append(make_logo(120))
        box.append(self._done_summary)

        page = make_status_page(
            'You are all set',
            'Welcome to InterOS, by Inter Computing.',
            box, icon_name=None)

        # Add the action buttons below the status page content.
        actions = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        actions.set_halign(Gtk.Align.CENTER)
        actions.append(finish)
        actions.append(website)

        scrolled = Gtk.ScrolledWindow()
        scrolled.set_vexpand(True)
        scrolled.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        holder = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        holder.append(page)
        holder.append(actions)

        toolbar = Adw.ToolbarView()
        toolbar.add_top_bar(Adw.HeaderBar())
        toolbar.set_content(scrolled)
        scrolled.set_child(holder)
        return self._page('done', 'Done', toolbar)

    # ------------------------------------------------------------- account
    def _on_account_changed(self, *_args):
        fullname = self._fullname_row.get_text().strip()
        username = self._username_row.get_text().strip()
        password = self._password_row.get_text()
        confirm = self._confirm_row.get_text()

        valid = bool(
            fullname and USERNAME_RE.match(username) and len(password) >= 6
            and password == confirm)
        self._create_button.set_sensitive(valid)

    def _show_account_error(self, text):
        self._account_banner.set_title(text)
        self._account_banner.set_revealed(True)

    def _on_create_account(self, *_args):
        self._account_banner.set_revealed(False)
        fullname = self._fullname_row.get_text().strip()
        username = self._username_row.get_text().strip()
        password = self._password_row.get_text()
        confirm = self._confirm_row.get_text()

        if not fullname:
            self._show_account_error('Enter your full name.')
            return
        if not USERNAME_RE.match(username):
            self._show_account_error(
                'Usernames use lowercase letters, digits, "_" and "-".')
            return
        if len(password) < 6:
            self._show_account_error('Use a password with at least 6 characters.')
            return
        if password != confirm:
            self._show_account_error('The passwords do not match.')
            return

        if os.geteuid() == 0:
            argv = [CREATE_USER_HELPER]
        else:
            argv = ['sudo', '-n', CREATE_USER_HELPER]

        if not os.path.exists(CREATE_USER_HELPER):
            self._show_account_error(
                'The account helper is not installed on this system.')
            return

        try:
            result = subprocess.run(
                argv,
                input=f'{username}\n{fullname}\n{password}\n',
                text=True, capture_output=True, timeout=60)
        except (OSError, subprocess.TimeoutExpired) as exc:
            self._show_account_error(f'Could not create the account: {exc}')
            return

        if result.returncode != 0:
            message = (result.stderr or result.stdout or '').strip()
            self._show_account_error(
                message or 'Could not create the account.')
            return

        self._created_user = username
        self._create_button.set_sensitive(False)
        self._go('github')

    # -------------------------------------------------------------- github
    def _update_github_status(self):
        if self._github_login:
            self._github_status.set_label(f'Connected as {self._github_login}')
        else:
            self._github_status.set_label('Not connected')

    def _on_connect_github(self, *_args):
        self._github_banner.set_revealed(False)
        self._github_banner.set_title('')
        if self._gh_process is not None:
            return

        gh = shutil.which('gh')
        if not gh:
            self._github_banner.set_title(
                'GitHub CLI (gh) is not installed. Install the "gh" package '
                'and try again.')
            self._github_banner.set_revealed(True)
            return

        self._connect_button.set_sensitive(False)
        self._github_code_label.set_visible(False)
        self._github_hint.set_visible(False)
        self._github_status.set_label('Waiting for authorization…')
        self._gh_cancel = False

        env = dict(os.environ)
        # Stop gh from opening a browser itself; the app opens the page.
        env['BROWSER'] = 'true'
        argv = [
            gh, 'auth', 'login', '--hostname', 'github.com',
            '--git-protocol', 'https', '--web', '--skip-ssh-key',
        ]
        try:
            self._gh_process = subprocess.Popen(
                argv, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT, text=True, bufsize=1, env=env)
        except OSError as exc:
            self._connect_button.set_sensitive(True)
            self._github_banner.set_title(f'Could not start gh: {exc}')
            self._github_banner.set_revealed(True)
            return

        thread = threading.Thread(target=self._watch_gh, daemon=True)
        thread.start()

    def _watch_gh(self):
        process = self._gh_process
        try:
            if process.stdin:
                try:
                    process.stdin.write('Y\n')
                    process.stdin.flush()
                except OSError:
                    pass
        except Exception:
            pass

        code_shown = False
        for line in process.stdout:
            text = line.strip()
            if not text:
                continue
            match = re.search(r'one-time code:\s*([A-Z0-9-]+)', text)
            if match:
                code = match.group(1)
                GLib.idle_add(self._show_device_code, code)
                code_shown = True
            if 'Press Enter' in text and process.stdin:
                try:
                    process.stdin.write('\n')
                    process.stdin.flush()
                except OSError:
                    pass

        returncode = process.wait()
        login = None
        if returncode == 0 and not self._gh_cancel:
            try:
                out = subprocess.run(
                    ['gh', 'api', 'user', '--jq', '.login'],
                    capture_output=True, text=True, timeout=30)
                if out.returncode == 0:
                    login = out.stdout.strip() or None
            except (OSError, subprocess.TimeoutExpired):
                login = None

        GLib.idle_add(self._on_gh_finished, returncode, login, code_shown)

    def _show_device_code(self, code):
        self._github_code_label.set_label(code)
        self._github_code_label.set_visible(True)
        self._github_hint.set_label(
            'Enter this code at github.com/login/device')
        self._github_hint.set_visible(True)
        try:
            Gio.AppInfo.launch_default_for_uri(
                'https://github.com/login/device', None)
        except GLib.Error:
            pass
        return False

    def _on_gh_finished(self, returncode, login, code_shown):
        self._gh_process = None
        self._connect_button.set_sensitive(True)
        self._github_code_label.set_visible(False)
        self._github_hint.set_visible(False)

        if login:
            self._github_login = login
            self._update_github_status()
            self._github_banner.set_title(f'Connected to GitHub as {login}.')
            self._github_banner.set_revealed(True)
        elif returncode == 0:
            self._github_login = 'GitHub'
            self._update_github_status()
            self._github_banner.set_title('Connected to GitHub.')
            self._github_banner.set_revealed(True)
        else:
            self._update_github_status()
            self._github_banner.set_title(
                'GitHub connection did not finish. Try again when you are ready.')
            self._github_banner.set_revealed(True)
        return False

    def cancel_github(self):
        self._gh_cancel = True
        process = self._gh_process
        if process is not None:
            try:
                process.terminate()
            except OSError:
                pass

    # ---------------------------------------------------------------- done
    def _prepare_done(self):
        account = (f'Account: {self._created_user} (created)'
                   if self._created_user else 'Account: skipped')
        github = (f'GitHub: connected as {self._github_login}'
                  if self._github_login
                  else 'GitHub: not connected yet')
        self._done_summary.set_label(f'{PRODUCT}\n\n{account}\n{github}')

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
        elif tag == 'github':
            self._update_github_status()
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
            self.window.connect('close-request', self._on_close_request)
        self.window.present()

    def _on_close_request(self, *_args):
        self.window.cancel_github()
        return False


def main():
    app = WelcomeApp()
    return app.run(sys.argv)


if __name__ == '__main__':
    sys.exit(main())
